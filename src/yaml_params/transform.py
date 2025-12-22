"""Key transformation utilities for YAML processing."""

from typing import Any, Dict


def flatten_dict(
    d: Dict[str, Any], parent_key: str = "", sep: str = "_"
) -> Dict[str, Any]:
    """Flatten a nested dictionary, joining keys with a separator.

    Args:
        d: Dictionary to flatten
        parent_key: Parent key prefix for nested items
        sep: Separator to use between keys

    Returns:
        Flattened dictionary with keys like "parent_child"

    Example:
        >>> flatten_dict({"foo": "bar", "baz": {"a": 1, "b": 2}})
        {'foo': 'bar', 'baz_a': 1, 'baz_b': 2}
    """
    items: list[tuple[str, Any]] = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def transform_keys(
    settings: Dict[str, Any],
    prefix: str = "",
    suffix: str = "",
    uppercase: bool = False,
    lowercase: bool = False,
) -> Dict[str, Any]:
    """Transform dictionary keys with prefix, suffix, and case conversion.

    Args:
        settings: Dictionary with keys to transform
        prefix: Prefix to add to all keys
        suffix: Suffix to add to all keys
        uppercase: Convert keys to uppercase
        lowercase: Convert keys to lowercase

    Returns:
        Dictionary with transformed keys

    Example:
        >>> transform_keys({"foo": "bar"}, prefix="MY_", uppercase=True)
        {'MY_FOO': 'bar'}
    """
    transformed: Dict[str, Any] = {}
    for key, value in settings.items():
        transformed_key = key

        # Apply prefix
        if prefix:
            transformed_key = f"{prefix}{transformed_key}"

        # Apply suffix
        if suffix:
            transformed_key = f"{transformed_key}{suffix}"

        # Apply case conversion
        if uppercase:
            transformed_key = transformed_key.upper()
        elif lowercase:
            transformed_key = transformed_key.lower()

        transformed[transformed_key] = value

    return transformed


def reverse_transform_key(
    key: str,
    prefix: str = "",
    suffix: str = "",
    uppercase: bool = False,
    lowercase: bool = False,
) -> str:
    """Reverse transform a key to its original form.

    Args:
        key: Transformed key
        prefix: Prefix that was applied
        suffix: Suffix that was applied
        uppercase: Whether uppercase was applied
        lowercase: Whether lowercase was applied

    Returns:
        Original key before transformation
    """
    original = key

    # Reverse prefix first (before case conversion)
    if prefix and original.startswith(prefix):
        original = original[len(prefix) :]

    # Reverse suffix
    if suffix and original.endswith(suffix):
        original = original[: -len(suffix)]

    # Reverse case transformation last
    if uppercase:
        original = original.lower()
    elif lowercase:
        original = original.upper()

    return original
