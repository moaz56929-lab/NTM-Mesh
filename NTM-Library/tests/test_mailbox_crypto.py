from ntm_mesh.mesh import crypto
from ntm_mesh.mesh.tasks import execute_task
from pathlib import Path


def test_mailbox_encryption_roundtrip_and_wrong_key():
    priv,pub=crypto.gen_x25519(); wrong,_=crypto.gen_x25519()
    envelope=crypto.mailbox_encrypt(pub,{"challenge":"private-value","node":"n"})
    assert crypto.mailbox_decrypt(priv,envelope)=={"challenge":"private-value","node":"n"}
    try: crypto.mailbox_decrypt(wrong,envelope); assert False
    except Exception: pass


def test_task_allowlist_and_file_hash_scoped(tmp_path,monkeypatch):
    home=tmp_path/"home"; home.mkdir(); transfer=home/"transfer"; transfer.mkdir()
    (transfer/"hello.txt").write_text("hello")
    monkeypatch.setenv("NTM_TRANSFER_DIR",str(transfer))
    ok=execute_task({"id":"1","task_type":"hash_file","payload":{"path":"hello.txt"}},home)
    assert ok["state"]=="completed" and ok["result"]["size"]==5
    denied=execute_task({"id":"2","task_type":"shell","payload":{"cmd":"id"}},home)
    assert denied["state"]=="failed"
    outside=execute_task({"id":"3","task_type":"hash_file","payload":{"path":"../../etc/passwd"}},home)
    assert outside["state"]=="failed"


def test_dataset_mailbox_key_pin_rejects_replacement(tmp_path,monkeypatch):
    import json
    import ntm_mesh.mailbox as mailbox
    class FakeBackend:
        def get(self,path):
            if path=="mailbox/controller.json": return json.dumps({"schema":1,"controller_mailbox_pub":"attacker-key"}).encode()
    monkeypatch.setattr(mailbox,"_backend",lambda repo,token:FakeBackend())
    try:
        mailbox.mailbox_join(repo="repo/dataset",token="hf-token",enroll_token="one-time",name="n",internal_address="172.19.2.2",home=tmp_path,controller_pub="pinned-controller-key")
        assert False,"pin mismatch must reject"
    except RuntimeError as exc:
        assert "pinned Controller key" in str(exc)
