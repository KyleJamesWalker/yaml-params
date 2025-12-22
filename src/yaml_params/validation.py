"""Validation utilities for required keys and configuration."""

import os
from typing import Any, Dict, List


def validate_required_keys(
    required_keys: List[str],
    transformed_settings: Dict[str, Any],
    separator: str = "_",
) -> None:
    """Validate that all required keys exist and have non-null values.

    A required key is valid if:
    1. It exists in the environment, OR
    2. It exists in transformed_settings with a non-null value, OR
    3. If the key doesn't exist exactly, check if any keys start with key + separator
       (e.g., "BAZ" matches "BAZ_A", "BAZ_B", etc.) and all such keys are non-null

    Args:
        required_keys: List of keys that must exist (in their final transformed form)
        transformed_settings: Dictionary of transformed settings that will be exported
        separator: Separator used for flattening (used to detect nested keys)

    Raises:
        ValueError: If any required key is missing or has a null value
    """
    missing_keys = []

    for key in required_keys:
        # Check if the key exists in environment
        if key in os.environ:
            continue

        # Check if key exists exactly in transformed_settings with a non-null value
        if key in transformed_settings:
            if transformed_settings[key] is None:
                missing_keys.append(key)
            continue

        # If key doesn't exist exactly, check for nested keys (key + separator + ...)
        prefix = f"{key}{separator}"
        nested_keys = [k for k in transformed_settings.keys() if k.startswith(prefix)]

        if nested_keys:
            # Found nested keys - check that all are non-null
            null_nested_keys = [
                k
                for k in nested_keys
                if transformed_settings[k] is None and k not in os.environ
            ]
            if null_nested_keys:
                missing_keys.extend(null_nested_keys)
        else:
            # No exact match and no nested keys - key is missing
            missing_keys.append(key)

    if missing_keys:
        raise ValueError(
            f"Required keys are missing or null: {', '.join(missing_keys)}. "
            "These keys must either exist in the environment or be provided with non-null values."
        )
