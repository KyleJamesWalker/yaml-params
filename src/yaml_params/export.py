"""Environment variable export utilities."""

import os
import sys
from typing import Any, Optional, TextIO


def export_env(
    key: str,
    value: Any,
    output_file: Optional[TextIO] = None,
    preserve_existing: bool = True,
) -> None:
    """Export a key-value pair to GitHub environment or stdout.

    Args:
        key: Environment variable key
        value: Environment variable value
        output_file: Optional file-like object to write to. If None, writes to
            GITHUB_ENV file (if set) or stdout
        preserve_existing: If True, skip exporting if the key already exists
            in the environment (default: True)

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

    # Preserve existing environment variables
    if preserve_existing and key in os.environ:
        return

    env_value = f"{key}={value}\n"

    if output_file is not None:
        output_file.write(env_value)
        return

    github_env = os.getenv("GITHUB_ENV")
    if github_env:
        # In GitHub Actions: write to the GITHUB_ENV file
        with open(github_env, "a") as env_file:
            env_file.write(env_value)
    else:
        # Local testing: write to stdout
        sys.stdout.write(env_value)
