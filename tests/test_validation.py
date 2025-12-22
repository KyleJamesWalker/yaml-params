"""Tests for validation functionality."""

import pytest

from yaml_params.validation import validate_required_keys


class TestValidateRequiredKeys:
    """Test cases for validate_required_keys function."""

    def test_validate_required_keys_all_present(self):
        """Test validation when all required keys are present."""
        transformed = {"KEY1": "value1", "KEY2": "value2", "KEY3": "value3"}
        validate_required_keys(["KEY1", "KEY2"], transformed)

    def test_validate_required_keys_missing(self):
        """Test validation when required keys are missing."""
        transformed = {"KEY1": "value1"}
        with pytest.raises(ValueError, match="Required keys are missing"):
            validate_required_keys(["KEY1", "KEY2", "KEY3"], transformed)

    def test_validate_required_keys_in_environment(self, monkeypatch):
        """Test validation when required keys exist in environment."""
        monkeypatch.setenv("KEY2", "env_value")
        transformed = {"KEY1": "value1"}
        validate_required_keys(["KEY1", "KEY2"], transformed)  # Should not raise

    def test_validate_required_keys_with_prefix(self):
        """Test validation with prefix transformation."""
        transformed = {"PREFIX_KEY1": "value1", "PREFIX_KEY2": "value2"}
        validate_required_keys(["PREFIX_KEY1", "PREFIX_KEY2"], transformed)

    def test_validate_required_keys_with_uppercase(self):
        """Test validation with uppercase transformation."""
        transformed = {"KEY1": "value1", "KEY2": "value2"}
        validate_required_keys(["KEY1", "KEY2"], transformed)

    def test_validate_required_keys_none_value_fails(self):
        """Test validation fails when key exists but has None value."""
        transformed = {"key1": None}

        with pytest.raises(ValueError, match="Required keys are missing or null"):
            validate_required_keys(["key1"], transformed)

    def test_validate_required_keys_none_value_in_env_passes(self, monkeypatch):
        """Test validation passes when key is None in settings but exists in environment."""
        monkeypatch.setenv("key1", "env_value")
        transformed = {"key1": None}

        # Should pass because it exists in environment
        validate_required_keys(["key1"], transformed)  # Should not raise

    def test_validate_required_keys_nested_keys_all_valid(self):
        """Test validation with nested keys (top-level key expands to nested keys)."""
        transformed = {"BAZ_A": 10, "BAZ_B": 20}
        # BAZ doesn't exist exactly, but BAZ_A and BAZ_B do and are non-null
        validate_required_keys(["BAZ"], transformed, separator="_")  # Should not raise

    def test_validate_required_keys_nested_keys_one_null(self):
        """Test validation fails when nested key has null value."""
        transformed = {"BAZ_A": 10, "BAZ_B": None}
        with pytest.raises(ValueError, match="Required keys are missing or null"):
            validate_required_keys(["BAZ"], transformed, separator="_")

    def test_validate_required_keys_nested_keys_in_env(self, monkeypatch):
        """Test validation passes when nested key exists in environment."""
        monkeypatch.setenv("BAZ_B", "env_value")
        transformed = {"BAZ_A": 10, "BAZ_B": None}
        # BAZ_B is in environment, so it's valid
        validate_required_keys(["BAZ"], transformed, separator="_")  # Should not raise
