"""Tests for main processing functionality."""

from io import StringIO

import pytest

from yaml_params.config import Config
from yaml_params.processor import process_and_export


class TestProcessAndExport:
    """Test cases for process_and_export function."""

    def test_process_and_export_basic(self, sample_yaml_string):
        """Test basic processing and export."""
        config = Config(settings=sample_yaml_string)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "database_host=localhost\n" in content
        assert "database_port=5432\n" in content
        assert "api_key=secret123\n" in content

    def test_process_and_export_with_prefix(self, sample_yaml_string):
        """Test processing with prefix."""
        config = Config(settings=sample_yaml_string, prefix="APP_")
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "APP_database_host=localhost\n" in content
        assert "APP_database_port=5432\n" in content

    def test_process_and_export_with_uppercase(self, sample_yaml_string):
        """Test processing with uppercase conversion."""
        config = Config(settings=sample_yaml_string, uppercase=True)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "DATABASE_HOST=localhost\n" in content
        assert "DATABASE_PORT=5432\n" in content

    def test_process_and_export_with_custom_separator(self, complex_yaml_string):
        """Test processing with custom separator."""
        config = Config(settings=complex_yaml_string, separator=".")
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "app.config.database.host=db.example.com\n" in content

    def test_process_and_export_defaults_and_settings(
        self, defaults_yaml_file, settings_yaml_file
    ):
        """Test processing with both defaults and settings."""
        config = Config(
            defaults=str(defaults_yaml_file), settings=str(settings_yaml_file)
        )
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        # Settings override defaults
        assert "database_port=3306\n" in content  # From settings
        assert "database_host=localhost\n" in content  # From defaults
        assert "database_ssl=True\n" in content  # From defaults (Python bool)
        assert "database_timeout=30\n" in content  # From settings

    def test_process_and_export_preserve_existing(
        self, sample_yaml_string, monkeypatch
    ):
        """Test that existing environment variables are preserved."""
        monkeypatch.setenv("database_host", "existing_value")
        config = Config(settings=sample_yaml_string)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        # Should not export database_host since it exists
        assert "database_host=" not in content
        # But should export other keys
        assert "database_port=5432\n" in content

    def test_process_and_export_required_keys_valid(self, sample_yaml_string):
        """Test processing with required keys that are present."""
        config = Config(
            settings=sample_yaml_string, required_keys=["database_host", "api_key"]
        )
        output = StringIO()
        process_and_export(config, output_file=output)  # Should not raise

    def test_process_and_export_required_keys_missing(self, sample_yaml_string):
        """Test processing with required keys that are missing."""
        config = Config(settings=sample_yaml_string, required_keys=["missing_key"])
        output = StringIO()
        with pytest.raises(ValueError, match="Required keys are missing"):
            process_and_export(config, output_file=output)

    def test_process_and_export_none_string_normalization(self):
        """Test that 'None' string is normalized to None."""
        config = Config(defaults="None", settings='{"key": "value"}')
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "key=value\n" in content

    def test_process_and_export_file_path(self, sample_yaml_file):
        """Test processing with file path."""
        config = Config(settings=str(sample_yaml_file))
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "database_host=localhost\n" in content

    def test_process_and_export_all_transformations(self, sample_yaml_string):
        """Test processing with all transformations."""
        config = Config(
            settings=sample_yaml_string,
            prefix="MY_",
            suffix="_VAR",
            uppercase=True,
            separator=".",
        )
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        assert "MY_DATABASE.HOST_VAR=localhost\n" in content

    def test_process_and_export_invalid_config(self):
        """Test that invalid config raises error."""
        config = Config()  # No sources
        output = StringIO()
        with pytest.raises(ValueError, match="No YAML sources provided"):
            process_and_export(config, output_file=output)

    def test_process_and_export_invalid_yaml(self):
        """Test that invalid YAML raises error."""
        config = Config(settings="invalid: yaml: [unclosed")
        output = StringIO()
        with pytest.raises(ValueError, match="Invalid YAML content"):
            process_and_export(config, output_file=output)

    def test_process_and_export_nonexistent_file(self):
        """Test that nonexistent file raises error."""
        config = Config(settings="/nonexistent/file.yaml")
        output = StringIO()
        with pytest.raises(FileNotFoundError):
            process_and_export(config, output_file=output)
