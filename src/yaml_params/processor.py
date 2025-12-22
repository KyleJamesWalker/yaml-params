"""Main processing logic for YAML to environment variable conversion."""

from typing import Any, Dict, Optional, TextIO

from yaml_params.config import Config
from yaml_params.export import export_env
from yaml_params.transform import flatten_dict, transform_keys
from yaml_params.validation import validate_required_keys
from yaml_params.yaml_loader import load_settings


def process_and_export(
    config: Config, output_file: Optional[TextIO] = None
) -> Dict[str, Any]:
    """Process YAML sources and export to environment variables.

    Args:
        config: Configuration object with all processing options
        output_file: Optional file-like object to write to. If None, uses
            GITHUB_ENV file or stdout

    Returns:
        Dictionary of all transformed key-value pairs

    Raises:
        FileNotFoundError: If a file path doesn't exist
        ValueError: If configuration or YAML content is invalid, or if required keys are missing
    """
    config.validate()

    # Normalize 'None' strings to actual None
    defaults_source = (
        None
        if (config.defaults is None or config.defaults.lower() == "none")
        else config.defaults
    )
    settings_source = (
        None
        if (config.settings is None or config.settings.lower() == "none")
        else config.settings
    )

    # Load YAML sources (defaults + settings merged)
    action_settings = load_settings(defaults_source, settings_source)

    # Flatten nested dictionaries
    flattened_settings = flatten_dict(action_settings, sep=config.separator)

    # Apply transformations to keys
    transformed_settings = transform_keys(
        flattened_settings,
        prefix=config.prefix,
        suffix=config.suffix,
        uppercase=config.uppercase,
        lowercase=config.lowercase,
    )

    # Validate required keys (after transformation)
    if config.required_keys:
        validate_required_keys(
            config.required_keys,
            transformed_settings,
            separator=config.separator,
        )

    # Export to environment
    for key, value in transformed_settings.items():
        export_env(
            key,
            value,
            output_file=output_file,
            output_dests=config.output_dests if output_file is None else None,
        )

    # Return the transformed settings for use in outputs
    return transformed_settings
