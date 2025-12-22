"""Tests for Config class."""

import pytest

from yaml_params.config import Config


class TestConfig:
    """Test cases for Config class."""

    def test_config_init_defaults(self):
        """Test Config initialization with default values."""
        config = Config()
        assert config.defaults is None
        assert config.settings is None
        assert config.separator == "_"
        assert config.prefix == ""
        assert config.suffix == ""
        assert config.uppercase is False
        assert config.lowercase is False
        assert config.required_keys == []

    def test_config_init_custom(self):
        """Test Config initialization with custom values."""
        config = Config(
            defaults="defaults.yaml",
            settings="settings.yaml",
            separator=".",
            prefix="PREFIX_",
            suffix="_SUFFIX",
            uppercase=True,
            required_keys=["KEY1", "KEY2"],
        )
        assert config.defaults == "defaults.yaml"
        assert config.settings == "settings.yaml"
        assert config.separator == "."
        assert config.prefix == "PREFIX_"
        assert config.suffix == "_SUFFIX"
        assert config.uppercase is True
        assert config.lowercase is False
        assert config.required_keys == ["KEY1", "KEY2"]

    def test_config_validate_both_uppercase_lowercase(self):
        """Test that validation fails when both uppercase and lowercase are True."""
        config = Config(defaults="test.yaml", uppercase=True, lowercase=True)
        with pytest.raises(ValueError, match="Cannot use both uppercase and lowercase"):
            config.validate()

    def test_config_validate_no_sources(self):
        """Test that validation fails when no YAML sources are provided."""
        config = Config()
        with pytest.raises(ValueError, match="No YAML sources provided"):
            config.validate()

    def test_config_validate_with_defaults(self):
        """Test that validation passes with defaults only."""
        config = Config(defaults="test.yaml")
        config.validate()  # Should not raise

    def test_config_validate_with_settings(self):
        """Test that validation passes with settings only."""
        config = Config(settings="test.yaml")
        config.validate()  # Should not raise

    def test_config_validate_with_both(self):
        """Test that validation passes with both defaults and settings."""
        config = Config(defaults="defaults.yaml", settings="settings.yaml")
        config.validate()  # Should not raise

    def test_config_required_keys_empty_list(self):
        """Test that required_keys defaults to empty list."""
        config = Config(defaults="test.yaml")
        assert config.required_keys == []

    def test_config_required_keys_custom(self):
        """Test that required_keys can be set."""
        config = Config(defaults="test.yaml", required_keys=["KEY1", "KEY2", "KEY3"])
        assert config.required_keys == ["KEY1", "KEY2", "KEY3"]

    def test_config_output_dests_default(self):
        """Test that output_dests defaults to GITHUB_ENV."""
        config = Config(defaults="test.yaml")
        assert config.output_dests == ["GITHUB_ENV"]

    def test_config_output_dests_custom(self):
        """Test that output_dests can be set."""
        config = Config(
            defaults="test.yaml", output_dests=["GITHUB_ENV", "GITHUB_OUTPUT"]
        )
        assert config.output_dests == ["GITHUB_ENV", "GITHUB_OUTPUT"]

    def test_config_validate_invalid_output_dest(self):
        """Test that validation fails with invalid output destination."""
        config = Config(
            defaults="test.yaml", output_dests=["GITHUB_ENV", "INVALID_DEST"]
        )
        with pytest.raises(ValueError, match="Invalid output destinations"):
            config.validate()

    def test_config_validate_valid_output_dests(self):
        """Test that validation passes with valid output destinations."""
        config = Config(
            defaults="test.yaml", output_dests=["GITHUB_ENV", "GITHUB_OUTPUT"]
        )
        config.validate()  # Should not raise

    def test_config_validate_separator_too_long(self):
        """Test that validation fails when separator is longer than one character."""
        config = Config(defaults="test.yaml", separator="__")
        with pytest.raises(ValueError, match="Separator must be a single character"):
            config.validate()
