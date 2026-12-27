"""Exercise fixture-confined base state without reading an operator's configuration."""

from iaiops.core.runtime import config, secretstore


def test_config_and_synthetic_store_are_confined_to_the_test_root(isolated_iaiops_home):
    root = isolated_iaiops_home
    # Refuse before opening anything if fixture isolation ever regresses.
    assert config.default_config_path().is_relative_to(root)
    assert secretstore.SECRETS_FILE.is_relative_to(root)
    assert secretstore.LEGACY_ENV_FILE.is_relative_to(root)
    store = secretstore.SecretStore.unlock("synthetic-energy-test-only")
    updated = store.set("synthetic-fixture", "synthetic-value")
    assert updated.get("synthetic-fixture") == "synthetic-value"
    reopened = secretstore.SecretStore.unlock("synthetic-energy-test-only")
    assert reopened.get("synthetic-fixture") == "synthetic-value"
    assert secretstore.SECRETS_FILE.exists()
