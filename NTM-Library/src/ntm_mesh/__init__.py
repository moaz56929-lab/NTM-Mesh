"""NTM Mesh modular networking framework (lazy imports keep the mesh engine dependency-light)."""
__version__ = "0.5.0"
__all__ = ["NTM", "Branch", "BranchState", "MeshClient", "NTMResolver", "EnrollmentForm", "add_server"]


def __getattr__(name):
    if name in ("NTM", "Branch", "BranchState"):
        from .core import runtime
        return getattr(runtime, name)
    if name == "MeshClient":
        from .branches.communication.client import MeshClient
        return MeshClient
    if name == "NTMResolver":
        from .branches.communication.naming import NTMResolver
        return NTMResolver
    if name == "EnrollmentForm":
        from .enrollment import EnrollmentForm
        return EnrollmentForm
    if name == "add_server":
        from .cloud import add_server
        return add_server
    raise AttributeError(name)
