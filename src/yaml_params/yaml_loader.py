"""YAML loading utilities."""

import os
from typing import Optional

import yaml
import yamlsettings
from yamlsettings.yamldict import YAMLDict


def load_yaml_source(source: Optional[str]) -> YAMLDict:
    """Load YAML from a file path, YAML string, or None.

    Args:
        source: File path (str), YAML content (str), or None

    Returns:
        Parsed YAML content as YAMLDict, or empty YAMLDict if source is None

    Raises:
        FileNotFoundError: If source is a file path that doesn't exist
        ValueError: If source is invalid YAML content

    Example:
        >>> load_yaml_source("key: value")  # doctest: +SKIP
        YAMLDict({'key': 'value'})
    """
    if source is None:
        return YAMLDict()

    # Check if it's a file path that exists
    if os.path.exists(source):
        return yamlsettings.load(source)

    # Determine if it looks like a file path
    is_single_line = "\n" not in source.strip()
    looks_like_file = source.endswith((".yaml", ".yml")) or (
        is_single_line and os.sep in source and ":" not in source
    )

    # Try to parse as YAML content first
    # This handles cases where YAML content contains path separators (e.g., "/api/v1")
    try:
        parsed = yaml.safe_load(source)
        # If parsing returns a dict, treat as YAML content (even if it looks like a file path)
        if isinstance(parsed, dict):
            return YAMLDict(parsed)
        # If parsing returns a list, convert to dict
        if isinstance(parsed, list):
            return YAMLDict({})
        # If parsing returns None or empty, return empty dict
        if parsed is None:
            return YAMLDict({})
        # If it's a simple value (string, number, bool) and looks like a file path, treat as file path
        if looks_like_file:
            raise FileNotFoundError(
                f"YAML file not found: '{source}'. "
                "Please provide a valid file path, YAML content string, or 'None' to skip."
            )
        # Otherwise, wrap simple values in a dict
        return YAMLDict({"value": parsed})
    except yaml.YAMLError:
        # Parsing failed - if it looks like a file path, raise FileNotFoundError
        if looks_like_file:
            raise FileNotFoundError(
                f"YAML file not found: '{source}'. "
                "Please provide a valid file path, YAML content string, or 'None' to skip."
            )

        # If it doesn't look like a file path, re-raise the YAML error
        raise ValueError(
            "Invalid YAML content. "
            "Please provide valid YAML content, a file path, or 'None' to skip."
        )


def load_settings(defaults: Optional[str], settings: Optional[str]) -> YAMLDict:
    """Load and merge YAML settings from defaults and settings sources.

    Note: Environment variables are not used to override YAML settings.
    Existing environment variables are preserved and not overwritten.

    Args:
        defaults: Path to defaults YAML file, YAML content string, or None
        settings: Path to settings YAML file, YAML content string, or None

    Returns:
        Merged YAMLDict with settings (settings override defaults)

    Raises:
        FileNotFoundError: If a file path doesn't exist
        ValueError: If YAML content is invalid
    """
    action_settings = load_yaml_source(defaults)
    action_settings.update(load_yaml_source(settings))
    return action_settings
