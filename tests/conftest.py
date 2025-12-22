"""Pytest fixtures and configuration."""

import tempfile
from pathlib import Path
from typing import Generator

import pytest


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_yaml_file(temp_dir: Path) -> Path:
    """Create a sample YAML file for testing."""
    yaml_file = temp_dir / "test.yaml"
    yaml_file.write_text(
        """
database:
  host: localhost
  port: 5432
api:
  key: secret123
"""
    )
    return yaml_file


@pytest.fixture
def nested_yaml_file(temp_dir: Path) -> Path:
    """Create a nested YAML file for testing."""
    yaml_file = temp_dir / "nested.yaml"
    yaml_file.write_text(
        """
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
    )
    return yaml_file


@pytest.fixture
def defaults_yaml_file(temp_dir: Path) -> Path:
    """Create a defaults YAML file for testing."""
    yaml_file = temp_dir / "defaults.yaml"
    yaml_file.write_text(
        """
database:
  host: localhost
  port: 5432
  ssl: true
cache:
  enabled: false
"""
    )
    return yaml_file


@pytest.fixture
def settings_yaml_file(temp_dir: Path) -> Path:
    """Create a settings YAML file for testing."""
    yaml_file = temp_dir / "settings.yaml"
    yaml_file.write_text(
        """
database:
  port: 3306
  timeout: 30
api:
  key: new_secret
"""
    )
    return yaml_file


@pytest.fixture
def null_values_yaml_file(temp_dir: Path) -> Path:
    """Create a YAML file with null values for testing required keys."""
    yaml_file = temp_dir / "nulls.yaml"
    yaml_file.write_text(
        """
baz:
  a: null
  b: null
  c: value
foo: null
"""
    )
    return yaml_file


@pytest.fixture
def github_env_file(temp_dir: Path) -> Path:
    """Create a mock GITHUB_ENV file."""
    env_file = temp_dir / "github_env"
    return env_file


@pytest.fixture
def mock_github_env(monkeypatch: pytest.MonkeyPatch, github_env_file: Path) -> Path:
    """Mock GITHUB_ENV environment variable."""
    monkeypatch.setenv("GITHUB_ENV", str(github_env_file))
    return github_env_file


@pytest.fixture
def github_output_file(temp_dir: Path) -> Path:
    """Create a mock GITHUB_OUTPUT file."""
    output_file = temp_dir / "github_output"
    return output_file


@pytest.fixture
def mock_github_output(
    monkeypatch: pytest.MonkeyPatch, github_output_file: Path
) -> Path:
    """Mock GITHUB_OUTPUT environment variable."""
    monkeypatch.setenv("GITHUB_OUTPUT", str(github_output_file))
    return github_output_file


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clean environment variables for testing."""
    # Remove GITHUB_ENV and GITHUB_OUTPUT if they exist
    monkeypatch.delenv("GITHUB_ENV", raising=False)
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)


@pytest.fixture
def sample_yaml_string() -> str:
    """Sample YAML content as string."""
    return """
database:
  host: localhost
  port: 5432
api:
  key: secret123
"""


@pytest.fixture
def complex_yaml_string() -> str:
    """Complex nested YAML content as string."""
    return """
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
