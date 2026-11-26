# NTM Mesh Python Library 0.5.0

Python 3.12+ library. The `cloud` optional extra installs Hugging Face Hub for Dataset mailbox transport.

## Install
```bash
pip install .
pip install ".[cloud]"  # private Dataset mailbox transport
```

## Direct Controller enrollment
```python
import ntm_mesh
ntm_mesh.add_server("node_config.json")
```
Requires HTTPS Controller URL and one-use token in the configured environment variables.

## Notebook Dataset mailbox
See `CLOUD_NODE_GUIDE_AR.md`. Configure private HF Dataset repo/token as runtime secrets, then:
```python
import ntm_mesh
ntm_mesh.add_server("ntm-kaggle.json")
```
Enrollment request/proof are encrypted via the Dataset mailbox. Administrator approval is still required. Start `ntm-mesh run` to poll for the encrypted approved bundle and operate.

## Security capabilities
- TLS 1.3 mutual peer certs, CA trust, node ID pinning.
- Signed state with expiry and anti-rollback.
- Encrypted/signed event spool and Dataset transport.
- Allowlisted SSH-less tasks; no shell.
- Application DNS resolver; system DNS setup is manual.

## Limits
Provider lifecycle API, actual notebook session checkpoint/restore, NAT relay, direct node-to-node transfer, host-wide DNS integration and remote firewall management remain incomplete.
