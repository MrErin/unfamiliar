"""Tests for configuration loading and API key resolution.

Tests load_config, resolve_api_key, get_campaign_dir, _has_strict_permissions
from config.py.
Uses tmp_path for config files, monkeypatch for env vars and home directory.
"""

from __future__ import annotations

import hashlib
import os
import stat
import sys
from pathlib import Path

import pytest

from unfamiliar.config import (
    APIKeyError,
    ConfigError,
    UnfamiliarConfig,
    _has_strict_permissions,
    get_campaign_dir,
    load_config,
    resolve_api_key,
)


class TestLoadConfig:
    """Tests for load_config function."""

    def test_loads_defaults_when_file_missing(self, tmp_path: Path):
        """Missing config file returns defaults and creates the file."""
        config_path = tmp_path / "config.toml"

        config = load_config(config_path)

        assert config.provider == "anthropic"
        assert config.token_budget == 50000
        assert config.theme == "film_noir"
        assert config.api_keys == {}
        assert config_path.exists()

    def test_loads_from_toml_file(self, tmp_path: Path):
        """Config is loaded from TOML file."""
        config_path = tmp_path / "config.toml"
        config_path.write_text("""
[general]
provider = "glm"
token_budget = 100000
theme = "cyberpunk"

[api_keys]
anthropic = "sk-test-key"
""")

        # Set strict permissions so api_keys are loaded
        config_path.chmod(0o600)
        config = load_config(config_path)

        assert config.provider == "glm"
        assert config.token_budget == 100000
        assert config.theme == "cyberpunk"
        assert config.api_keys == {"anthropic": "sk-test-key"}

    def test_empty_file_returns_defaults(self, tmp_path: Path):
        """Empty config file returns defaults."""
        config_path = tmp_path / "config.toml"
        config_path.write_text("")

        config = load_config(config_path)

        assert config.provider == "anthropic"
        assert config.api_keys == {}

    def test_whitespace_only_file_returns_defaults(self, tmp_path: Path):
        """Config file with only whitespace returns defaults."""
        config_path = tmp_path / "config.toml"
        config_path.write_text("   \n\n   ")

        config = load_config(config_path)

        assert config.provider == "anthropic"

    def test_invalid_toml_raises_config_error(self, tmp_path: Path):
        """Invalid TOML raises ConfigError."""
        config_path = tmp_path / "config.toml"
        config_path.write_text("not valid toml [[[")

        with pytest.raises(ConfigError) as exc_info:
            load_config(config_path)

        assert "Failed to parse" in str(exc_info.value)

    def test_creates_parent_directory(self, tmp_path: Path):
        """Parent directory is created if it doesn't exist."""
        config_path = tmp_path / "subdir" / "config.toml"
        assert not config_path.parent.exists()

        load_config(config_path)

        assert config_path.parent.exists()

    def test_api_keys_skipped_without_strict_permissions(self, tmp_path: Path):
        """API keys are not loaded if file permissions are too permissive."""
        config_path = tmp_path / "config.toml"
        config_path.write_text("""
[api_keys]
anthropic = "sk-test-key"
""")
        # Permissive mode (group readable)
        config_path.chmod(0o640)

        config = load_config(config_path)

        assert config.api_keys == {}


class TestResolveApiKey:
    """Tests for resolve_api_key function."""

    def test_provider_env_var_takes_precedence(self, monkeypatch):
        """Provider-specific env var is used first."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "provider-key")
        monkeypatch.setenv("UNFAMILIAR_API_KEY", "generic-key")
        config = UnfamiliarConfig(api_keys={"anthropic": "config-key"})

        result = resolve_api_key("anthropic", config)

        assert result == "provider-key"

    def test_generic_env_var_used_if_provider_var_missing(self, monkeypatch):
        """Generic env var is used when provider-specific is missing."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.setenv("UNFAMILIAR_API_KEY", "generic-key")
        config = UnfamiliarConfig(api_keys={"anthropic": "config-key"})

        result = resolve_api_key("anthropic", config)

        assert result == "generic-key"

    def test_config_key_used_if_no_env_vars(self, monkeypatch):
        """Config file key is used when no env vars are set."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("UNFAMILIAR_API_KEY", raising=False)
        config = UnfamiliarConfig(api_keys={"anthropic": "config-key"})

        result = resolve_api_key("anthropic", config)

        assert result == "config-key"

    def test_raises_api_key_error_when_not_found(self, monkeypatch):
        """APIKeyError raised when no key is available."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("UNFAMILIAR_API_KEY", raising=False)
        config = UnfamiliarConfig(api_keys={})

        with pytest.raises(APIKeyError) as exc_info:
            resolve_api_key("anthropic", config)

        assert "No API key found" in str(exc_info.value)
        assert "ANTHROPIC_API_KEY" in str(exc_info.value)

    def test_handles_unknown_provider(self, monkeypatch):
        """Unknown provider checks generic env var and config."""
        monkeypatch.setenv("UNFAMILIAR_API_KEY", "generic-key")
        config = UnfamiliarConfig(api_keys={})

        result = resolve_api_key("unknown_provider", config)

        assert result == "generic-key"


class TestGetCampaignDir:
    """Tests for get_campaign_dir function."""

    def test_returns_path_with_repo_name_and_hash(self, tmp_path: Path, monkeypatch):
        """Campaign dir has format <repo_name>-<hash>."""
        # Patch _BASE_DIR to use tmp_path
        monkeypatch.setattr(
            "unfamiliar.config._BASE_DIR",
            tmp_path / ".unfamiliar",
        )

        repo_path = tmp_path / "myproject"
        repo_path.mkdir()

        result = get_campaign_dir(repo_path)

        assert result.parent.name == "campaigns"
        assert result.name.startswith("myproject-")
        # Hash is 6 hex characters
        parts = result.name.split("-")
        assert len(parts[-1]) == 6

    def test_hash_is_deterministic(self, tmp_path: Path, monkeypatch):
        """Same repo path always produces same hash."""
        monkeypatch.setattr(
            "unfamiliar.config._BASE_DIR",
            tmp_path / ".unfamiliar",
        )

        repo_path = tmp_path / "myproject"
        repo_path.mkdir()

        result1 = get_campaign_dir(repo_path)
        result2 = get_campaign_dir(repo_path)

        assert result1 == result2

    def test_hash_matches_expected_value(self, tmp_path: Path, monkeypatch):
        """Hash is first 6 chars of SHA-256 of absolute path."""
        monkeypatch.setattr(
            "unfamiliar.config._BASE_DIR",
            tmp_path / ".unfamiliar",
        )

        repo_path = tmp_path / "myproject"
        repo_path.mkdir()

        result = get_campaign_dir(repo_path)

        # Compute expected hash
        absolute_path = str(repo_path.resolve())
        expected_hash = hashlib.sha256(absolute_path.encode()).hexdigest()[:6]

        assert expected_hash in result.name

    def test_creates_campaigns_directory(self, tmp_path: Path, monkeypatch):
        """Campaigns directory is created if it doesn't exist."""
        base_dir = tmp_path / ".unfamiliar"
        monkeypatch.setattr("unfamiliar.config._BASE_DIR", base_dir)

        repo_path = tmp_path / "myproject"
        repo_path.mkdir()

        result = get_campaign_dir(repo_path)

        assert (base_dir / "campaigns").exists()

    def test_reuses_existing_dir_with_matching_marker(
        self, tmp_path: Path, monkeypatch
    ):
        """Existing dir with matching .repo_path marker is reused."""
        monkeypatch.setattr(
            "unfamiliar.config._BASE_DIR",
            tmp_path / ".unfamiliar",
        )

        repo_path = tmp_path / "myproject"
        repo_path.mkdir()

        # First call creates the dir
        result1 = get_campaign_dir(repo_path)

        # Create marker file
        result1.mkdir(parents=True, exist_ok=True)
        (result1 / ".repo_path").write_text(str(repo_path.resolve()))

        # Second call should return same dir
        result2 = get_campaign_dir(repo_path)

        assert result1 == result2


class TestHasStrictPermissions:
    """Tests for _has_strict_permissions helper."""

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")
    def test_mode_600_returns_true(self, tmp_path: Path):
        """Mode 600 (owner-only) returns True."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        test_file.chmod(0o600)

        assert _has_strict_permissions(test_file) is True

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")
    def test_mode_400_returns_true(self, tmp_path: Path):
        """Mode 400 (owner read-only) returns True."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        test_file.chmod(0o400)

        assert _has_strict_permissions(test_file) is True

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")
    def test_mode_640_returns_false(self, tmp_path: Path):
        """Mode 640 (group readable) returns False."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        test_file.chmod(0o640)

        assert _has_strict_permissions(test_file) is False

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")
    def test_mode_644_returns_false(self, tmp_path: Path):
        """Mode 644 (world readable) returns False."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        test_file.chmod(0o644)

        assert _has_strict_permissions(test_file) is False

    @pytest.mark.skipif(sys.platform == "win32", reason="POSIX only")
    def test_nonexistent_file_returns_false(self, tmp_path: Path):
        """Nonexistent file returns False."""
        test_file = tmp_path / "nonexistent.txt"

        assert _has_strict_permissions(test_file) is False


class TestExceptions:
    """Tests for exception classes."""

    def test_config_error_is_exception(self):
        """ConfigError is an Exception subclass."""
        assert issubclass(ConfigError, Exception)

    def test_api_key_error_is_exception(self):
        """APIKeyError is an Exception subclass."""
        assert issubclass(APIKeyError, Exception)

    def test_config_error_message(self):
        """ConfigError preserves message."""
        exc = ConfigError("test message")
        assert str(exc) == "test message"

    def test_api_key_error_message(self):
        """APIKeyError preserves message."""
        exc = APIKeyError("no key found")
        assert str(exc) == "no key found"
