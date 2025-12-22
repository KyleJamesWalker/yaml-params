"""Tests for YAML loading functionality."""

import pytest

from yaml_params.yaml_loader import load_settings, load_yaml_source


class TestLoadYamlSource:
    """Test cases for load_yaml_source function."""

    def test_load_yaml_source_none(self):
        """Test loading None returns empty YAMLDict."""
        result = load_yaml_source(None)
        assert dict(result) == {}

    def test_load_yaml_source_string(self, sample_yaml_string):
        """Test loading YAML from string."""
        result = load_yaml_source(sample_yaml_string)
        assert dict(result) == {
            "database": {"host": "localhost", "port": 5432},
            "api": {"key": "secret123"},
        }

    def test_load_yaml_source_file(self, sample_yaml_file):
        """Test loading YAML from file."""
        result = load_yaml_source(str(sample_yaml_file))
        assert dict(result) == {
            "database": {"host": "localhost", "port": 5432},
            "api": {"key": "secret123"},
        }

    def test_load_yaml_source_file_not_found(self):
        """Test loading YAML from non-existent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError, match="YAML file not found"):
            load_yaml_source("/nonexistent/file.yaml")

    def test_load_yaml_source_invalid_yaml(self):
        """Test loading invalid YAML raises ValueError."""
        with pytest.raises(ValueError, match="Invalid YAML content"):
            load_yaml_source("invalid: yaml: content: [unclosed")

    def test_load_yaml_source_empty_string(self):
        """Test loading empty string returns empty dict."""
        result = load_yaml_source("")
        assert dict(result) == {}

    def test_load_yaml_source_empty_yaml(self):
        """Test loading YAML with only null returns empty dict."""
        result = load_yaml_source("null")
        assert dict(result) == {}

    def test_load_yaml_source_with_path_separators(self):
        """Test loading YAML content that contains path separators (e.g., /api/v1)."""
        yaml_content = """
api:
  endpoint: /api/v1
  timeout: 30
database:
  host: localhost
"""
        result = load_yaml_source(yaml_content)
        assert dict(result)["api"]["endpoint"] == "/api/v1"
        assert dict(result)["api"]["timeout"] == 30
        assert dict(result)["database"]["host"] == "localhost"


class TestLoadSettings:
    """Test cases for load_settings function."""

    def test_load_settings_none_none(self):
        """Test loading settings with both None."""
        result = load_settings(None, None)
        assert dict(result) == {}

    def test_load_settings_defaults_only(self, defaults_yaml_file):
        """Test loading settings with defaults only."""
        result = load_settings(str(defaults_yaml_file), None)
        assert "database" in dict(result)
        assert dict(result)["database"]["host"] == "localhost"
        assert dict(result)["database"]["port"] == 5432

    def test_load_settings_settings_only(self, settings_yaml_file):
        """Test loading settings with settings only."""
        result = load_settings(None, str(settings_yaml_file))
        assert "database" in dict(result)
        assert dict(result)["database"]["port"] == 3306

    def test_load_settings_merge(self, defaults_yaml_file, settings_yaml_file):
        """Test that settings override defaults when both are provided."""
        result = load_settings(str(defaults_yaml_file), str(settings_yaml_file))
        data = dict(result)
        # Settings override defaults
        assert data["database"]["port"] == 3306  # From settings
        assert data["database"]["host"] == "localhost"  # From defaults
        assert data["database"]["ssl"] is True  # From defaults
        assert data["database"]["timeout"] == 30  # From settings
        assert data["api"]["key"] == "new_secret"  # From settings
        assert data["cache"]["enabled"] is False  # From defaults

    def test_load_settings_string_inputs(self):
        """Test loading settings from string inputs."""
        defaults = "key1: value1\nkey2: value2"
        settings = "key2: value2_override\nkey3: value3"
        result = load_settings(defaults, settings)
        data = dict(result)
        assert data["key1"] == "value1"
        assert data["key2"] == "value2_override"  # Settings override
        assert data["key3"] == "value3"

    def test_load_yaml_source_list(self):
        """Test loading YAML that parses to a list returns empty dict."""
        result = load_yaml_source("- item1\n- item2\n- item3")
        assert dict(result) == {}

    def test_load_yaml_source_simple_value_not_file_path(self):
        """Test loading YAML that parses to a simple value (not a file path) wraps it."""
        # Simple string value that doesn't look like a file path
        result = load_yaml_source("simple_string_value")
        assert dict(result) == {"value": "simple_string_value"}

        # Number value
        result = load_yaml_source("42")
        assert dict(result) == {"value": 42}

        # Boolean value
        result = load_yaml_source("true")
        assert dict(result) == {"value": True}

    def test_load_yaml_source_invalid_yaml_looks_like_file_path(self):
        """Test loading invalid YAML that looks like a file path raises FileNotFoundError."""
        # Invalid YAML that looks like a file path and raises YAMLError
        # Use a string with path separator, no colon, and invalid YAML (tab character causes ScannerError)
        with pytest.raises(FileNotFoundError, match="YAML file not found"):
            load_yaml_source("path/to/file\t[")

        # Another case: invalid YAML with file-like path ending in .yaml
        # This needs to actually raise YAMLError - use a string that ends with .yaml
        # but has invalid syntax. Since "path/to/file.yaml[" parses as valid string,
        # we need something else. Let's use a string that ends with .yaml but has
        # a tab character which causes a scanner error
        with pytest.raises(FileNotFoundError, match="YAML file not found"):
            load_yaml_source("some/path/file.yaml\t[")
