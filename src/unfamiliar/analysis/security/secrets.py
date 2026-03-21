"""Secret detection using the detect-secrets library.

Scans source files for hardcoded secrets such as API keys, passwords,
and other sensitive data. Uses regex and entropy-based detection.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from unfamiliar.analysis.models import SecretFinding

logger = logging.getLogger(__name__)

# Maximum file size to scan (1MB) - larger files likely contain encoded data
MAX_FILE_SIZE = 1 * 1024 * 1024


def scan_for_secrets(
    file_paths: list[str],
    repo_path: Path,
) -> list[SecretFinding]:
    """Scan source files for hardcoded secrets using detect-secrets.

    Args:
        file_paths: List of file paths relative to repo root.
        repo_path: Path to the repository root.

    Returns:
        List of SecretFinding objects for detected secrets.
        Returns empty list on errors or if detect-secrets is unavailable.
    """
    try:
        from detect_secrets import SecretsCollection  # type: ignore[attr-defined]
        from detect_secrets.settings import default_settings
    except ImportError:
        logger.warning(
            "detect-secrets not installed, skipping secret scanning. "
            "Install with: pip install detect-secrets"
        )
        return []

    findings: list[SecretFinding] = []
    secrets = SecretsCollection()

    # Filter files to scan (skip binary and very large files)
    files_to_scan: list[str] = []
    for file_path in file_paths:
        full_path = repo_path / file_path

        # Skip if file doesn't exist
        if not full_path.is_file():
            continue

        # Skip very large files
        try:
            if full_path.stat().st_size > MAX_FILE_SIZE:
                logger.debug("Skipping large file: %s", file_path)
                continue
        except OSError as e:
            logger.debug("Could not access %s: %s", file_path, e)
            continue

        # Skip binary files by checking for null bytes
        try:
            content = full_path.read_bytes()
            if b"\x00" in content:
                logger.debug("Skipping binary file: %s", file_path)
                continue
        except OSError as e:
            logger.debug("Could not access %s: %s", file_path, e)
            continue

        files_to_scan.append(str(full_path))

    if not files_to_scan:
        return []

    # Scan files
    try:
        with default_settings():
            for file_to_scan in files_to_scan:
                try:
                    secrets.scan_file(file_to_scan)
                except (OSError, ValueError) as e:
                    logger.debug("Could not scan %s: %s", file_to_scan, e)
                    continue
    except (OSError, RuntimeError) as e:
        logger.warning("Secret scanning failed: %s", e)

    # Convert results to SecretFinding objects
    try:
        results = secrets.json()
        # Results are under the "results" key
        if "results" not in results:
            logger.debug("No results key in detect-secrets output")
            return []

        for file_path_str, file_findings in results["results"].items():
            # Convert absolute path back to relative path
            try:
                rel_path = str(Path(file_path_str).relative_to(repo_path))
            except ValueError:
                rel_path = file_path_str

            for finding in file_findings:
                secret_type = finding.get("type", "Unknown")
                line_number = finding.get("line_number", 0)

                # Skip confirmed false positives (is_secret=False)
                # Note: is_verified=True means the secret was confirmed REAL by
                # a plugin, so we DO want to report those. Only skip when
                # is_secret is explicitly False.
                if finding.get("is_secret") is False:
                    continue

                description = f"Potential {secret_type} detected"

                findings.append(
                    SecretFinding(
                        file_path=rel_path,
                        line_number=line_number,
                        secret_type=secret_type,
                        description=description,
                    )
                )
    except json.JSONDecodeError as e:
        logger.warning("Failed to parse detect-secrets results: %s", e)
    except ImportError as exc:
        raise ImportError(
            "detect-secrets is required for secret scanning. "
            "Install with: pip install detect-secrets"
        ) from exc

    return findings
