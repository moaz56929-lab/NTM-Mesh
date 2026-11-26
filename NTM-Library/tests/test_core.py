import asyncio
import pytest
from ntm_mesh import NTM, Branch
class B(Branch):
    name="test"
    async def start(self): self.started=True
    async def stop(self): self.started=False
def test_lifecycle():
    async def run():
        c=NTM(); b=B(); c.register(b); await c.start(); assert (await c.status())["branches"]["test"]["state"]=="running"; await c.stop()
    asyncio.run(run())
def test_duplicate():
    c=NTM(); c.register(B())
    with pytest.raises(ValueError): c.register(B())

def test_versions_include_registered_branches():
    core = NTM()
    core.register(B())

    versions = core.versions()

    assert versions["core"]["version"] == NTM.version
    assert versions["branches"]["test"]["version"] == B.version
    assert versions["branches"]["test"]["details"] == B.release_details
