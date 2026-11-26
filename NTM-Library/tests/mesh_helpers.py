"""Shared fixtures: an in-process Controller CA + N nodes with real certificates."""
import socket
import tempfile
import uuid
from pathlib import Path

from ntm_mesh.mesh import crypto, dataset, pki
from ntm_mesh.mesh.pki import CertAuthority, make_node_tls


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Lab:
    def __init__(self, names=("alpha", "beta")):
        self.ca = CertAuthority.create("lab")
        self.sign_key, self.sign_pub = crypto.gen_ed25519()
        self.ca_pem = pki.cert_pem(self.ca.cert)
        self.nodes = {}
        for i, name in enumerate(names, start=2):
            nid = str(uuid.uuid4())
            key_pem, csr = make_node_tls(name)
            cert = self.ca.sign_node_csr(csr, nid)
            self.nodes[name] = dict(id=nid, name=name, key_pem=key_pem, cert=cert, cert_pem=pki.cert_pem(cert),
                                    overlay=f"10.77.0.{i}", port=free_port(), fp=pki.fingerprint(cert))
        self.version = 0
        self.services, self.tunnels, self.rules, self.records, self.revoked = [], [], [], [], []

    def n(self, name):
        return self.nodes[name]

    def dataset(self, status=None):
        self.version += 1
        nodes = [{"id": v["id"], "name": v["name"], "overlay_ip": v["overlay"], "status": (status or {}).get(k, "active"),
                  "endpoint": {"host": "127.0.0.1", "port": v["port"]}, "cert_fp": v["fp"]}
                 for k, v in self.nodes.items()]
        return dataset.build(network_id="lab", version=self.version, nodes=nodes, records=self.records,
                             tlds=["ntm", "api"], services=self.services, tunnels=self.tunnels,
                             acl={"default": "deny", "rules": self.rules}, revoked_fps=self.revoked,
                             overlay_cidr="10.77.0.0/16", ttl_hours=1, signing_key=self.sign_key)


def tmpdir():
    return Path(tempfile.mkdtemp(prefix="ntm-test-"))
