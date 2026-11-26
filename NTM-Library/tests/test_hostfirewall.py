import pytest
from ntm_mesh.mesh.hostfirewall import preview, ruleset, validate

def test_ruleset_is_scoped_and_default_accept():
    text = ruleset(7443, ["203.0.113.0/24", "2001:db8::/32"])
    assert "table inet ntm_guard" in text
    assert "tcp dport 7443 drop" in text
    assert "203.0.113.0/24 tcp dport 7443 accept" in text
    assert "ip6 saddr 2001:db8::/32 tcp dport 7443 accept" in text
    assert "policy accept" in text
    assert "flush ruleset" not in text

def test_preview_explains_limited_scope():
    p = preview(7443, ["192.0.2.9"])
    assert p["port"] == 7443
    assert "Only inbound TCP" in p["scope"]

@pytest.mark.parametrize("port", [0, 65536, -1])
def test_invalid_port(port):
    with pytest.raises(ValueError):
        validate(port, [])

def test_invalid_network_rejected():
    with pytest.raises(ValueError):
        validate(7443, ["not-an-ip"])
