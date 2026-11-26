# Cloud / Notebook Node — NTM Mesh 0.5.0

## Dataset mailbox enrollment (Kaggle-style outbound-only runtime)

1. Configure a private Hugging Face Dataset in the Controller dashboard (Storage page).
2. Use a Fine-grained token scoped to this Dataset. Controller token is kept only by the Controller.
3. Create a separate repo-scoped HF token with read/write access for the Notebook. Add it to Notebook Secrets as `NTM_DATASET_TOKEN`; set `NTM_DATASET_REPO` to `owner/dataset`.
4. Create a one-use Enrollment Token in the dashboard; set `NTM_ENROLLMENT_TOKEN` in Notebook Secrets.
5. Put the following config in `/kaggle/working/ntm-kaggle.json` (adjust node name and private runtime address):

```json
{
  "node": {
    "name": "kaggle-ntm-01",
    "provider": "kaggle",
    "runtime": "ephemeral",
    "server_type": "cloud",
    "internal_address": "172.19.2.2",
    "peer_port": 7443,
    "home": "/kaggle/working/ntm-node"
  },
  "enrollment": {"token_env": "NTM_ENROLLMENT_TOKEN"},
  "mailbox": {
    "enabled": true,
    "repo_env": "NTM_DATASET_REPO",
    "token_env": "NTM_DATASET_TOKEN",
    "controller_pub": "COPY_CONTROLLER_MAILBOX_PUBLIC_KEY_FROM_DASHBOARD"
  }
}
```

6. Install the library with the HF optional extra and call:

```python
!pip install "ntm-mesh[cloud]"
import ntm_mesh
ntm_mesh.add_server("/kaggle/working/ntm-kaggle.json")
```

7. The node submits an encrypted Dataset mailbox request and proves possession of its identity key. Approve it in the Controller dashboard. Start its Agent:

```bash
ntm-mesh run --home /kaggle/working/ntm-node
```

The Agent polls the encrypted mailbox for the one-time approved bundle, then exchanges signed/encrypted status, events, Dataset updates, and allowlisted tasks through the private Dataset when the Controller endpoint is unreachable.

## Supported tasks
- `system_info`
- `collect_diagnostics` (does not include private keys or secret file contents)
- `runtime_checkpoint` (local metadata report; not a real Kaggle kernel checkpoint)
- `hash_file` (file inside transfer directory only; maximum 64 MiB)

No remote shell or arbitrary code execution is provided.

## Limits
- The Dataset is an asynchronous mailbox/spool, not a real-time broker. Polling delay and HF service availability affect response time.
- A Kaggle session is ephemeral and may stop; the node does not keep a session alive by itself.
- Provider Start/Stop/Restart and actual session checkpoint/restore are not implemented without a provider-specific adapter/API.
- Private Dataset token in the notebook is sensitive and must be scoped to this Dataset only; rotate it after suspected compromise.
- Peer direct connectivity may fail behind NAT/egress restrictions. Relay/NAT traversal is not complete.
