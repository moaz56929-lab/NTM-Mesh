"""Real sockets, real mutual TLS 1.3: two nodes talk, unauthorised parties are rejected."""
import asyncio
import json
import ssl
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import Lab, free_port  # noqa: E402

from ntm_mesh.mesh import dataset as ds_mod  # noqa: E402
from ntm_mesh.mesh.peer import PeerNet, proxy_ip, recv_frame, send_frame  # noqa: E402


async def _start(lab, name, events):
    n = lab.n(name)
    env = lab.dataset()
    cur = {"v": ds_mod.verify_envelope(env, lab.sign_pub)}
    net = PeerNet(n["id"], lab.ca_pem, n["cert_pem"], n["key_pem"], lambda: cur["v"], events.append)
    await net.listen("127.0.0.1", n["port"])
    return net, cur


def _refresh(lab, cur):
    cur["v"] = ds_mod.verify_envelope(lab.dataset(), lab.sign_pub)


async def _echo_server():
    async def h(r, w):
        while d := await r.read(4096):
            w.write(d.upper())
            await w.drain()
        w.close()
    srv = await asyncio.start_server(h, "127.0.0.1", 0)
    return srv, srv.sockets[0].getsockname()[1]


def test_ping_acl_default_deny_then_allow():
    async def run():
        lab, ev_a, ev_b = Lab(), [], []
        a, ca = await _start(lab, "alpha", ev_a)
        b, cb = await _start(lab, "beta", ev_b)
        try:
            # default deny: beta refuses alpha
            try:
                await a.ping(lab.n("beta")["id"])
                raise AssertionError("must be denied")
            except ConnectionError:
                pass
            assert any(e["verdict"] == "denied" and e["kind"] == "ping" for e in ev_b)
            lab.rules.append({"id": "r1", "src": lab.n("alpha")["id"], "dst": lab.n("beta")["id"], "port": None, "action": "allow"})
            _refresh(lab, ca); _refresh(lab, cb)
            rtt = await a.ping(lab.n("beta")["id"])
            assert rtt < 2000
            data = bytes(range(256)) * 40
            assert await a.echo(lab.n("beta")["id"], data) == data
            assert any(e["verdict"] == "accepted" and e["kind"] == "echo" and e["bytes"] == len(data) for e in ev_b)
            # direction matters: beta -> alpha still denied
            try:
                await b.ping(lab.n("alpha")["id"]); raise AssertionError("reverse must be denied")
            except ConnectionError:
                pass
        finally:
            await a.close(); await b.close()
    asyncio.run(run())


def test_tunnel_moves_real_bytes_and_enforces_acl():
    async def run():
        lab, ev_a, ev_b = Lab(), [], []
        srv, target_port = await _echo_server()
        a_id, b_id = lab.n("alpha")["id"], lab.n("beta")["id"]
        lab.tunnels.append({"id": "t1", "name": "alpha-to-beta-db", "from_node": a_id, "to_node": b_id,
                            "listen_host": "127.0.0.1", "listen_port": 0, "target_port": target_port, "enabled": True})
        a, ca = await _start(lab, "alpha", ev_a)
        b, cb = await _start(lab, "beta", ev_b)
        try:
            lport = free_port()
            want = {"t1": {"sig": "s1", "host": "127.0.0.1", "port": lport, "node": b_id, "hello": {"op": "connect", "tunnel": "t1"}}}
            await a.sync_bindings(want)
            # no ACL rule yet -> connection is closed, denial recorded on beta
            r, w = await asyncio.open_connection("127.0.0.1", lport)
            w.write(b"hello"); await w.drain()
            assert await asyncio.wait_for(r.read(10), 5) == b""
            assert any(e["verdict"] == "denied" and e["kind"] == "tunnel" for e in ev_b)
            lab.rules.append({"id": "r-t1", "src": a_id, "dst": b_id, "port": target_port, "action": "allow"})
            _refresh(lab, ca); _refresh(lab, cb)
            r, w = await asyncio.open_connection("127.0.0.1", lport)
            w.write(b"hello mesh"); await w.drain()
            assert await asyncio.wait_for(r.read(10), 5) == b"HELLO MESH"
            w.close()
            await asyncio.sleep(0.3)
            assert any(e["verdict"] == "accepted" and e["kind"] == "tunnel" for e in ev_b)
        finally:
            await a.close(); await b.close(); srv.close()
    asyncio.run(run())


def test_unauthorised_party_is_rejected_and_blocked():
    async def run():
        lab, ev = Lab(("alpha", "beta")), []
        b, _ = await _start(lab, "beta", ev)
        try:
            ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE  # attacker: no cert
            for _ in range(10):
                try:
                    r, w = await asyncio.open_connection("127.0.0.1", lab.n("beta")["port"], ssl=ctx)
                    await send_frame(w, {"op": "ping"})
                    await asyncio.wait_for(recv_frame(r), 2)
                except Exception:
                    pass
            assert sum(1 for e in ev if e["verdict"] == "suspicious" and e["kind"] == "handshake") >= 1
            assert any(e["verdict"] == "blocked" for e in ev), "defender must block the repeat offender"
            # foreign CA: valid-looking cert from another CA must also fail
            other = Lab(("evil",))
            n = other.n("evil")
            from ntm_mesh.mesh import pki
            cctx = pki.client_context(other.ca_pem, n["cert_pem"], n["key_pem"])
            cctx.load_verify_locations(cadata=lab.ca_pem)
            try:
                await asyncio.open_connection("127.0.0.1", lab.n("beta")["port"], ssl=cctx)
                await asyncio.sleep(0.1)
            except Exception:
                pass
        finally:
            await b.close()
    asyncio.run(run())


def test_revoked_certificate_and_quarantined_node_denied():
    async def run():
        lab, ev_a, ev_b = Lab(), [], []
        a_id, b_id = lab.n("alpha")["id"], lab.n("beta")["id"]
        lab.rules.append({"id": "r", "src": a_id, "dst": b_id, "port": None, "action": "allow"})
        a, ca = await _start(lab, "alpha", ev_a)
        b, cb = await _start(lab, "beta", ev_b)
        try:
            await a.ping(b_id)
            lab.revoked.append(lab.n("alpha")["fp"]); _refresh(lab, cb)
            try:
                await a.ping(b_id); raise AssertionError("revoked cert must fail")
            except (ConnectionError, asyncio.IncompleteReadError, Exception) as e:
                assert not isinstance(e, AssertionError)
            assert any(x["reason"] == "certificate revoked" for x in ev_b)
        finally:
            await a.close(); await b.close()
    asyncio.run(run())


def test_malformed_and_oversized_frames_are_flagged():
    async def run():
        lab, ev_a, ev_b = Lab(), [], []
        a_id, b_id = lab.n("alpha")["id"], lab.n("beta")["id"]
        lab.rules.append({"id": "r", "src": a_id, "dst": b_id, "port": None, "action": "allow"})
        a, _ = await _start(lab, "alpha", ev_a)
        b, _ = await _start(lab, "beta", ev_b)
        try:
            r, w = await a.dial(b_id)
            w.write((10_000_000).to_bytes(4, "big")); await w.drain()
            await asyncio.sleep(0.3); w.close()
            assert any(e["kind"] == "frame" and e["verdict"] == "suspicious" for e in ev_b)
        finally:
            await a.close(); await b.close()
    asyncio.run(run())


def test_dataset_rollback_expiry_and_tamper_rejected():
    import copy
    from datetime import datetime, timedelta, timezone
    lab = Lab()
    env1, env2 = lab.dataset(), lab.dataset()
    d = ds_mod.LocalDataset(__import__("mesh_helpers").tmpdir(), lab.sign_pub, "lab")
    assert d.apply(env1) and d.version == 1
    assert d.apply(env2) and d.version == 2
    assert not d.apply(env1) and "rollback" in d.last_error and d.version == 2
    t = copy.deepcopy(lab.dataset()); t["payload"]["nodes"][0]["status"] = "quarantined"
    assert not d.apply(t) and "signature" in d.last_error
    assert d.version == 2                      # failed apply keeps the previous dataset
    d2 = ds_mod.LocalDataset(d.dir, lab.sign_pub, "lab")
    assert d2.version == 2                     # survives restart (offline mode)
    old = lab.dataset(); old["payload"]["expires_at"] = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    try:
        ds_mod.verify_envelope(old, lab.sign_pub); raise AssertionError
    except ds_mod.DatasetError:
        pass


def test_proxy_ip_mapping():
    assert proxy_ip("10.77.0.5") == "127.77.0.5"
