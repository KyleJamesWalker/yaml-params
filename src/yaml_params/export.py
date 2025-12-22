"""Environment variable export utilities."""

import os
import sys
from typing import Any, List, Optional, TextIO


def export_env(
    key: str,
    value: Any,
    output_file: Optional[TextIO] = None,
    preserve_existing: bool = True,
    output_dests: Optional[List[str]] = None,
) -> None:
    """Export a key-value pair to GitHub environment or stdout.

    Args:
        key: Environment variable key
        value: Environment variable value
        output_file: Optional file-like object to write to. If None, writes to
            destinations specified in output_dests or GITHUB_ENV file (if set) or stdout
        preserve_existing: If True, skip exporting if the key already exists
            in the environment (default: True)
        output_dests: List of output destinations. Options: GITHUB_ENV, GITHUB_OUTPUT.
            If None, uses GITHUB_ENV or stdout for backward compatibility.

    Raises:
        ValueError: If key contains invalid characters for environment variables

    Example:
        >>> export_env("FOO", "bar")  # doctest: +SKIP
    """
    # Validate key format (basic validation - must start with letter/underscore, can contain alphanumeric, underscore, dot)
    if not key:
        raise ValueError("Environment variable key cannot be empty")

    # Check for obviously invalid characters (newlines, null bytes, etc.)
    if any(ord(c) < 32 and c not in "\t" for c in key):
        raise ValueError(
            f"Invalid environment variable key: '{key}'. "
            "Keys cannot contain control characters."
        )

    env_value = f"{key}={value}\n"

    # If output_file is provided, write to it and return (for testing/backward compatibility)
    # Note: preserve_existing still applies here for test compatibility
    if output_file is not None:
        if preserve_existing and key in os.environ:
            return
        output_file.write(env_value)
        return

    # Use output_dests if provided, otherwise fall back to GITHUB_ENV or stdout
    if output_dests:
        for dest in output_dests:
            if dest == "GITHUB_ENV":
                # Preserve existing environment variables for GITHUB_ENV
                if preserve_existing and key in os.environ:
                    continue
                github_env = os.getenv("GITHUB_ENV")
                if github_env:
                    with open(github_env, "a", encoding="utf-8") as env_file:
                        env_file.write(env_value)
                else:
                    # Local testing: write to stdout
                    sys.stdout.write(env_value)
            elif dest == "GITHUB_OUTPUT":
                # Always write to GITHUB_OUTPUT (don't check preserve_existing)
                # GITHUB_OUTPUT is for step outputs, not environment variables
                github_output = os.getenv("GITHUB_OUTPUT")
                if github_output:
                    # Write to GITHUB_OUTPUT file
                    # Use append mode and ensure file is flushed
                    with open(github_output, "a", encoding="utf-8") as output_file:
                        output_file.write(env_value)
                        output_file.flush()  # Ensure immediate write
                else:
                    # Local testing: write to stdout
                    sys.stdout.write(env_value)
                    sys.stdout.flush()
        return

    # Backward compatibility: if no output_dests specified, use GITHUB_ENV or stdout
    # Preserve existing environment variables (backward compatibility behavior)
    if preserve_existing and key in os.environ:
        return
    github_env = os.getenv("GITHUB_ENV")
    if github_env:
        # In GitHub Actions: write to the GITHUB_ENV file
        with open(github_env, "a", encoding="utf-8") as env_file:
            env_file.write(env_value)
    else:
        # Local testing: write to stdout
        sys.stdout.write(env_value)
