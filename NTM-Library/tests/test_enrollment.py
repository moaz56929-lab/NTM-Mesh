import pytest
from ntm_mesh.enrollment import EnrollmentForm


def test_enrollment_form_validation():
    form = EnrollmentForm(
        server_url="http://example.org",
        name="server-1",
        internal_address="192.168.1.5",
    )
    with pytest.raises(ValueError, match="HTTPS"):
        form.validate()
    form.server_url = "https://mesh.example"
    form.internal_address = "not-an-ip"
    with pytest.raises(ValueError):
        form.validate()


def test_local_loopback_http_allowed():
    form = EnrollmentForm(
        server_url="http://127.0.0.1:8000",
        name="node-1",
        internal_address="127.0.0.1",
    )
    form.validate()
