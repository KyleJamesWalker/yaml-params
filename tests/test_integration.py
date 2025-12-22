"""Integration tests for the complete workflow."""

from io import StringIO

import pytest

from yaml_params.config import Config
from yaml_params.processor import process_and_export


class TestIntegration:
    """Integration tests for complete workflows."""

    def test_complete_workflow_basic(self):
        """Test complete workflow from YAML to environment variables."""
        yaml_content = """
database:
  host: localhost
  port: 5432
api:
  key: secret123
"""
        config = Config(settings=yaml_content)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        lines = {line.strip() for line in content.strip().split("\n") if line.strip()}
        assert "database_host=localhost" in lines
        assert "database_port=5432" in lines
        assert "api_key=secret123" in lines

    def test_complete_workflow_with_transformations(self):
        """Test complete workflow with all transformations."""
        yaml_content = """
app:
  name: myapp
  version: 1.0.0
"""
        config = Config(
            settings=yaml_content,
            prefix="MY_",
            suffix="_VAR",
            uppercase=True,
            separator=".",
        )
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        lines = {line.strip() for line in content.strip().split("\n") if line.strip()}
        assert "MY_APP.NAME_VAR=myapp" in lines
        assert "MY_APP.VERSION_VAR=1.0.0" in lines

    def test_complete_workflow_defaults_and_settings(self, temp_dir):
        """Test complete workflow with defaults and settings files."""
        defaults_file = temp_dir / "defaults.yaml"
        defaults_file.write_text(
            """
database:
  host: localhost
  port: 5432
  ssl: true
"""
        )
        settings_file = temp_dir / "settings.yaml"
        settings_file.write_text(
            """
database:
  port: 3306
  timeout: 30
api:
  key: secret
"""
        )
        config = Config(defaults=str(defaults_file), settings=str(settings_file))
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        lines = {line.strip() for line in content.strip().split("\n") if line.strip()}
        # Settings override defaults
        assert "database_port=3306" in lines  # From settings
        assert "database_host=localhost" in lines  # From defaults
        assert "database_ssl=True" in lines  # From defaults (Python bool)
        assert "database_timeout=30" in lines  # From settings
        assert "api_key=secret" in lines  # From settings

    def test_complete_workflow_required_keys_validation(self):
        """Test complete workflow with required keys validation."""
        yaml_content = """
database:
  host: localhost
  port: 5432
"""
        config = Config(
            settings=yaml_content, required_keys=["database_host", "database_port"]
        )
        output = StringIO()
        process_and_export(config, output_file=output)  # Should not raise

    def test_complete_workflow_required_keys_failure(self):
        """Test complete workflow with required keys validation failure."""
        yaml_content = """
database:
  host: localhost
"""
        config = Config(
            settings=yaml_content, required_keys=["database_host", "missing_key"]
        )
        output = StringIO()
        with pytest.raises(ValueError, match="Required keys are missing"):
            process_and_export(config, output_file=output)

    def test_complete_workflow_preserve_environment(self, monkeypatch):
        """Test complete workflow preserves existing environment variables."""
        monkeypatch.setenv("existing_var", "preserved")  # Lowercase to match YAML key
        yaml_content = """
existing_var: new_value
new_var: value
"""
        config = Config(settings=yaml_content)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        # Should not export existing_var (preserved from env)
        assert "existing_var=" not in content
        # But should export new_var
        assert "new_var=value" in content

    def test_complete_workflow_complex_nested(self):
        """Test complete workflow with complex nested structure."""
        yaml_content = """
app:
  name: myapp
  version: 1.0.0
  config:
    database:
      host: db.example.com
      port: 5432
    cache:
      enabled: true
      ttl: 3600
"""
        config = Config(settings=yaml_content)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        lines = {line.strip() for line in content.strip().split("\n") if line.strip()}
        assert "app_name=myapp" in lines
        assert "app_version=1.0.0" in lines
        assert "app_config_database_host=db.example.com" in lines
        assert "app_config_database_port=5432" in lines
        assert "app_config_cache_enabled=True" in lines  # Python bool
        assert "app_config_cache_ttl=3600" in lines

    def test_complete_workflow_mixed_types(self):
        """Test complete workflow with mixed value types."""
        yaml_content = """
string: value
number: 42
boolean: true
null_value: null
list:
  - item1
  - item2
"""
        config = Config(settings=yaml_content)
        output = StringIO()
        process_and_export(config, output_file=output)
        content = output.getvalue()
        lines = {line.strip() for line in content.strip().split("\n") if line.strip()}
        assert "string=value" in lines
        assert "number=42" in lines
        assert "boolean=True" in lines  # Python bool
        assert "null_value=None" in lines
        assert "list=" in content  # List should be converted to string

    def test_complete_workflow_github_env_simulation(self, mock_github_env):
        """Test complete workflow simulating GitHub Actions environment."""
        yaml_content = """
key1: value1
key2: value2
"""
        config = Config(settings=yaml_content)
        process_and_export(config)  # No output_file, uses GITHUB_ENV
        content = mock_github_env.read_text()
        assert "key1=value1" in content
        assert "key2=value2" in content

    def test_complete_workflow_github_output_only(self, mock_github_output):
        """Test complete workflow exporting to GITHUB_OUTPUT only."""
        yaml_content = """
app:
  name: myapp
  version: 1.0.0
database:
  port: 5432
"""
        config = Config(settings=yaml_content, output_dests=["GITHUB_OUTPUT"])
        process_and_export(config)  # No output_file, uses GITHUB_OUTPUT
        content = mock_github_output.read_text()
        assert "app_name=myapp" in content
        assert "app_version=1.0.0" in content
        assert "database_port=5432" in content

    def test_complete_workflow_both_destinations(
        self, mock_github_env, mock_github_output
    ):
        """Test complete workflow exporting to both GITHUB_ENV and GITHUB_OUTPUT."""
        yaml_content = """
api:
  key: secret123
  timeout: 30
"""
        config = Config(
            settings=yaml_content,
            output_dests=["GITHUB_ENV", "GITHUB_OUTPUT"],
        )
        process_and_export(config)  # No output_file, uses both destinations
        env_content = mock_github_env.read_text()
        output_content = mock_github_output.read_text()
        # Both should contain the same values
        assert "api_key=secret123" in env_content
        assert "api_timeout=30" in env_content
        assert "api_key=secret123" in output_content
        assert "api_timeout=30" in output_content

    def test_complete_workflow_output_dests_with_transformations(
        self, mock_github_output
    ):
        """Test output_dests with key transformations."""
        yaml_content = """
database:
  host: localhost
  port: 5432
"""
        config = Config(
            settings=yaml_content,
            prefix="APP_",
            uppercase=True,
            output_dests=["GITHUB_OUTPUT"],
        )
        process_and_export(config)
        content = mock_github_output.read_text()
        assert "APP_DATABASE_HOST=localhost" in content
        assert "APP_DATABASE_PORT=5432" in content
