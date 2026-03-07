"""Configuration loading, API key resolution, and campaign directory management.

Reads user config from ~/.unfamiliar/config.toml. API keys are resolved
from environment variables first, falling back to the config file only
if file permissions are owner-only (mode 600).
"""

from __future__ import annotations

import hashlib
import os
import stat
import sys
from pathlib import Path

from pydantic import BaseModel, Field

from unfamiliar.constants import DEFAULT_PROVIDER, DEFAULT_THEME, DEFAULT_TOKEN_BUDGET

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

# Provider-specific env var names
_PROVIDER_ENV_VARS: dict[str, str] = {
    "anthropic": "ANTHROPIC_API_KEY",
    "glm": "GLM_API_KEY",
}
_GENERIC_ENV_VAR = "UNFAMILIAR_API_KEY"

_CONFIG_FILENAME = "config.toml"
_CAMPAIGNS_DIR = "campaigns"

_DEFAULT_CONFIG_CONTENT = f"""\
# Unfamiliar configuration
# See documentation for all options

[general]
provider = "{DEFAULT_PROVIDER}"
token_budget = {DEFAULT_TOKEN_BUDGET}
theme = "{DEFAULT_THEME}"

# API keys can be set here, but environment variables are preferred.
# If using this section, file permissions must be owner-only (chmod 600).
# [api_keys]
# anthropic = "sk-..."
"""


class UnfamiliarConfig(BaseModel):
    """User configuration loaded from ~/.unfamiliar/config.toml."""

    provider: str = Field(default=DEFAULT_PROVIDER)
    token_budget: int = Field(default=DEFAULT_TOKEN_BUDGET, gt=0)
    theme: str = Field(default=str(DEFAULT_THEME))
    api_keys: dict[str, str] = Field(default_factory=dict)
    config_path: Path | None = Field(default=None, exclude=True)


class ConfigError(Exception):
    """Raised when configuration is invalid or cannot be loaded."""


class APIKeyError(Exception):
    """Raised when an API key cannot be resolved for the given provider."""


def load_config(
    config_path: Path | None = None,
    base_dir: Path | None = None,
) -> UnfamiliarConfig:
    """Load configuration from TOML file.

    Creates the ~/.unfamiliar/ directory and a default config file if they
    don't exist. Returns defaults if the config file is missing or empty.

    Args:
        config_path: Explicit path to config file. Overrides base_dir.
        base_dir: Base directory for unfamiliar data. Defaults to ~/.unfamiliar.
    """
    _base = base_dir or (Path.home() / ".unfamiliar")
    path = config_path or (_base / _CONFIG_FILENAME)

    if not path.parent.exists():
        path.parent.mkdir(parents=True, mode=0o700)

    if not path.exists():
        path.write_text(_DEFAULT_CONFIG_CONTENT)
        path.chmod(0o600)
        return UnfamiliarConfig(config_path=path)

    try:
        raw = path.read_bytes()
        if not raw.strip():
            return UnfamiliarConfig(config_path=path)

        data = tomllib.loads(raw.decode())
    except Exception as exc:
        raise ConfigError(f"Failed to parse {path}: {exc}") from exc

    general = data.get("general", {})
    api_keys: dict[str, str] = {}

    # Only load API keys if file permissions are strict
    if "api_keys" in data and _has_strict_permissions(path):
        api_keys = data["api_keys"]

    return UnfamiliarConfig(
        provider=general.get("provider", DEFAULT_PROVIDER),
        token_budget=general.get("token_budget", DEFAULT_TOKEN_BUDGET),
        theme=general.get("theme", str(DEFAULT_THEME)),
        api_keys=api_keys,
        config_path=path,
    )


def resolve_api_key(provider: str, config: UnfamiliarConfig) -> str:
    """Resolve an API key for the given provider.

    Lookup order:
    1. Provider-specific environment variable (e.g., ANTHROPIC_API_KEY)
    2. Generic UNFAMILIAR_API_KEY environment variable
    3. Config file api_keys section (only if permissions are strict)

    Raises APIKeyError if no key is found.
    """
    env_var = _PROVIDER_ENV_VARS.get(provider)
    if env_var:
        key = os.environ.get(env_var)
        if key:
            return key

    generic_key = os.environ.get(_GENERIC_ENV_VAR)
    if generic_key:
        return generic_key

    config_key = config.api_keys.get(provider)
    if config_key:
        return config_key

    env_hint = f" ({env_var})" if env_var else ""
    raise APIKeyError(
        f"No API key found for provider '{provider}'. "
        f"Set the{env_hint} environment variable, "
        f"or add it to ~/.unfamiliar/config.toml under [api_keys]."
    )


def get_campaign_dir(
    repo_path: Path,
    base_dir: Path | None = None,
) -> Path:
    """Return the campaign storage directory for a given repository.

    Format: ~/.unfamiliar/campaigns/<repo-name>-<hash>/
    Hash is first 6 characters of SHA-256 of the absolute repo path.
    Appends -1, -2, etc. on hash collision with a different repo path.

    Args:
        repo_path: Path to the repository.
        base_dir: Base directory for unfamiliar data. Defaults to ~/.unfamiliar.
    """
    _base = base_dir or (Path.home() / ".unfamiliar")
    campaigns_base = _base / _CAMPAIGNS_DIR
    campaigns_base.mkdir(parents=True, exist_ok=True)

    absolute_path = str(repo_path.resolve())
    path_hash = hashlib.sha256(absolute_path.encode()).hexdigest()[:6]
    repo_name = repo_path.resolve().name

    candidate = campaigns_base / f"{repo_name}-{path_hash}"

    if not candidate.exists():
        return candidate

    # Check if existing directory belongs to this repo
    if _campaign_matches_repo(candidate, absolute_path):
        return candidate

    # Hash collision — try suffixed variants
    for suffix in range(1, 100):
        candidate = campaigns_base / f"{repo_name}-{path_hash}-{suffix}"
        if not candidate.exists():
            return candidate
        if _campaign_matches_repo(candidate, absolute_path):
            return candidate

    raise ConfigError(
        f"Too many campaign directory hash collisions for '{repo_name}'"
    )


def _campaign_matches_repo(campaign_dir: Path, repo_absolute_path: str) -> bool:
    """Check if a campaign directory belongs to the given repo path.

    Reads the campaign's stored repo_path from its database or marker file.
    Returns False if the directory exists but can't be read or doesn't match.
    """
    # Marker file stores the original repo path for quick lookup
    marker = campaign_dir / ".repo_path"
    if marker.exists():
        try:
            stored_path = marker.read_text().strip()
            return stored_path == repo_absolute_path
        except OSError:
            return False
    return False


def _has_strict_permissions(path: Path) -> bool:
    """Check if a file has owner-only permissions (mode 600 or stricter).

    Returns False on Windows where POSIX permissions don't apply.
    """
    if sys.platform == "win32":
        return False

    try:
        file_stat = path.stat()
        mode = file_stat.st_mode
        # Check that group and other have no permissions
        return not (mode & (stat.S_IRWXG | stat.S_IRWXO))
    except OSError:
        return False
