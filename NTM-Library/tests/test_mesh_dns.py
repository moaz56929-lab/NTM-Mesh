import asyncio, socket, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import Lab  # noqa: E402
from ntm_mesh.mesh import dataset as D, names  # noqa: E402
from ntm_mesh.mesh.dnsserver import DnsServer, _enc_name  # noqa: E402


def _q(name, qt=1):
    return struct.pack("!HHHHHH", 0x1234, 0x0100, 1, 0, 0, 0) + _enc_name(name) + struct.pack("!HH", qt, 1)


def test_private_dns_answers_ntm_api_subdomains_fail_closed_and_never_forwards():
    async def run():
        lab = Lab(); me = lab.n("alpha")["id"]
        lab.records += [{"name": "server.ntm", "type": "A", "value": "10.77.0.3", "ttl": 60},
                        {"name": "api.server.ntm", "type": "CNAME", "value": "server.ntm", "ttl": 60},
                        {"name": "server.api", "type": "A", "value": "10.77.0.2", "ttl": 60},
                        {"name": "*.apps.ntm", "type": "A", "value": "10.77.0.3", "ttl": 60}]
        ds = D.verify_envelope(lab.dataset(), lab.sign_pub); ev = []
        srv, port = await DnsServer.start("127.0.0.1", 0, lambda: ds, me, ev.append)
        loop = asyncio.get_running_loop()

        async def ask(n, t=1):
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.setblocking(False); s.sendto(_q(n, t), ("127.0.0.1", port))
            d = await asyncio.wait_for(loop.sock_recv(s, 600), 2); s.close()
            return d[3] & 15, struct.unpack("!H", d[6:8])[0], d
        try:
            assert (await ask("server.ntm"))[:2] == (0, 1)
            assert (await ask("api.server.ntm"))[:2] == (0, 2)          # CNAME + A
            assert (await ask("server.api"))[:2] == (0, 1)              # own overlay IP -> 127.0.0.1
            assert (await ask("deep.x.apps.ntm"))[:2] == (0, 1)         # wildcard
            assert (await ask("nope.ntm"))[0] == 3                      # NXDOMAIN
            assert (await ask("google.com"))[0] == 5                    # REFUSED: never forwarded
            srv.transport.sendto(b"\x00" * 7, ("127.0.0.1", port))      # garbage must not crash it
            await asyncio.sleep(0.1)
            assert (await ask("server.ntm"))[0] == 0
            assert any(e["verdict"] == "suspicious" for e in ev)
        finally:
            srv.close()
    asyncio.run(run())


def test_namespace_rules():
    assert names.validate_name("api.server.ntm", ["ntm"]) == "api.server.ntm"
    for bad, tl in (("evil.com", ["ntm"]), ("a.b", ["ntm"]), ("x.*.ntm", ["ntm"]), ("-a.ntm", ["ntm"]), ("a" * 64 + ".ntm", ["ntm"])):
        try:
            names.validate_name(bad, tl); raise AssertionError(bad)
        except names.NameError_:
            pass
    for tld in ("com", "io", "local", "x"):
        try:
            names.validate_tld(tld); raise AssertionError(tld)
        except names.NameError_:
            pass
    assert names.validate_tld("corp") == "corp"
