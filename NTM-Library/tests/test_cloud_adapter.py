from ntm_mesh.cloud_adapter import registry, MetadataAdapter

def test_provider_discovery_is_truthful_and_lifecycle_not_faked():
    caps=registry.discover("kaggle",{"runtime":"ephemeral","capabilities":["heartbeat","mesh_ping"]})
    assert caps.provider=="kaggle" and caps.runtime=="ephemeral"
    assert caps.capabilities==["heartbeat","mesh_ping"]
    assert caps.lifecycle_supported is False and caps.checkpoint_supported is False
    assert registry.get("kaggle").perform("stop","session")['ok'] is False
