import json
import pytest
from ntm_mesh.cloud import add_server


def test_add_server_requires_controller_and_token_env(tmp_path, monkeypatch):
    config = tmp_path / "node.json"
    config.write_text(json.dumps({"node": {"name": "test-node", "internal_address": "10.0.0.2"}}))
    monkeypatch.delenv("NTM_CONTROL_ENDPOINT", raising=False)
    monkeypatch.delenv("NTM_ENROLLMENT_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="NTM_CONTROL_ENDPOINT"):
        add_server(config)


def test_add_server_requires_token_env_after_controller(tmp_path, monkeypatch):
    config = tmp_path / "node.json"
    config.write_text(json.dumps({"node": {"name": "test-node", "internal_address": "10.0.0.2"}}))
    monkeypatch.setenv("NTM_CONTROL_ENDPOINT", "https://controller.example")
    monkeypatch.delenv("NTM_ENROLLMENT_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="NTM_ENROLLMENT_TOKEN"):
        add_server(config)


def test_mailbox_add_server_uses_dataset_secrets(tmp_path,monkeypatch):
    config=tmp_path/"node.json"
    config.write_text(json.dumps({"node":{"name":"kaggle-test","internal_address":"172.19.2.2","provider":"kaggle","runtime":"ephemeral","home":str(tmp_path/"node-home")},
      "enrollment":{"token_env":"NTM_ENROLLMENT_TOKEN"},"mailbox":{"enabled":True,"repo_env":"NTM_DATASET_REPO","token_env":"NTM_DATASET_TOKEN","controller_pub":"pinned-test-key"}}))
    monkeypatch.setenv("NTM_ENROLLMENT_TOKEN","one-time-enroll-test")
    monkeypatch.setenv("NTM_DATASET_REPO","owner/private-dataset")
    monkeypatch.setenv("NTM_DATASET_TOKEN","hf-test-token")
    import ntm_mesh.mailbox as mb
    monkeypatch.setattr(mb,"mailbox_join",lambda **kw:{"status":"pending","repo":kw["repo"],"name":kw["name"],"pinned":kw["controller_pub"]})
    from ntm_mesh import add_server
    out=add_server(config)
    assert out["result"]["status"]=="pending" and out["node"]["provider"]=="kaggle" and out["result"]["pinned"]=="pinned-test-key"


def test_add_server_export_is_lazy_and_callable():
    from ntm_mesh import add_server
    assert callable(add_server)
