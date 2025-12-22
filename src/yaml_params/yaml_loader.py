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

    # Check if it's a file path
    if os.path.exists(source):
        return yamlsettings.load(source)

    # Check if it looks like a file path (contains path separators or ends with .yaml/.yml)
    if os.sep in source or source.endswith((".yaml", ".yml")):
        raise FileNotFoundError(
            f"YAML file not found: '{source}'. "
            "Please provide a valid file path, YAML content string, or 'None' to skip."
        )

    # Otherwise, treat as YAML content string
    try:
        parsed = yaml.safe_load(source) or {}
        # Convert regular dict to YAMLDict for compatibility with yamlsettings
        return YAMLDict(parsed)
    except yaml.YAMLError as e:
        raise ValueError(
            f"Invalid YAML content: {e}. "
            "Please provide valid YAML content, a file path, or 'None' to skip."
        ) from e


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
