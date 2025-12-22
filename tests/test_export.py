"""Tests for environment variable export functionality."""

from io import StringIO

import pytest

from yaml_params.export import export_env


class TestExportEnv:
    """Test cases for export_env function."""

    def test_export_env_to_file(self):
        """Test exporting to a file-like object."""
        output = StringIO()
        export_env("TEST_KEY", "test_value", output_file=output)
        assert output.getvalue() == "TEST_KEY=test_value\n"

    def test_export_env_preserve_existing(self, monkeypatch):
        """Test that existing environment variables are preserved."""
        monkeypatch.setenv("EXISTING_KEY", "existing_value")
        output = StringIO()
        export_env(
            "EXISTING_KEY", "new_value", output_file=output, preserve_existing=True
        )
        assert output.getvalue() == ""  # Should not write

    def test_export_env_overwrite_existing(self, monkeypatch):
        """Test that existing environment variables can be overwritten."""
        monkeypatch.setenv("EXISTING_KEY", "existing_value")
        output = StringIO()
        export_env(
            "EXISTING_KEY", "new_value", output_file=output, preserve_existing=False
        )
        assert output.getvalue() == "EXISTING_KEY=new_value\n"

    def test_export_env_github_env(self, mock_github_env):
        """Test exporting to GITHUB_ENV file."""
        export_env("GITHUB_KEY", "github_value")
        content = mock_github_env.read_text()
        assert "GITHUB_KEY=github_value\n" in content

    def test_export_env_stdout(self, clean_env, capsys):
        """Test exporting to stdout when GITHUB_ENV is not set."""
        export_env("STDOUT_KEY", "stdout_value")
        captured = capsys.readouterr()
        assert captured.out == "STDOUT_KEY=stdout_value\n"

    def test_export_env_multiple_values(self):
        """Test exporting multiple values."""
        output = StringIO()
        export_env("KEY1", "value1", output_file=output)
        export_env("KEY2", "value2", output_file=output)
        export_env("KEY3", "value3", output_file=output)
        content = output.getvalue()
        assert "KEY1=value1\n" in content
        assert "KEY2=value2\n" in content
        assert "KEY3=value3\n" in content

    def test_export_env_special_characters(self):
        """Test exporting values with special characters."""
        output = StringIO()
        export_env("KEY", "value with spaces", output_file=output)
        assert output.getvalue() == "KEY=value with spaces\n"

    def test_export_env_numeric_value(self):
        """Test exporting numeric values."""
        output = StringIO()
        export_env("NUMBER", 42, output_file=output)
        assert output.getvalue() == "NUMBER=42\n"

    def test_export_env_boolean_value(self):
        """Test exporting boolean values."""
        output = StringIO()
        export_env("BOOL_TRUE", True, output_file=output)
        export_env("BOOL_FALSE", False, output_file=output)
        content = output.getvalue()
        assert "BOOL_TRUE=True\n" in content
        assert "BOOL_FALSE=False\n" in content

    def test_export_env_none_value(self):
        """Test exporting None values."""
        output = StringIO()
        export_env("NONE_KEY", None, output_file=output)
        assert output.getvalue() == "NONE_KEY=None\n"

    def test_export_env_append_to_github_env(self, mock_github_env):
        """Test that multiple exports append to GITHUB_ENV file."""
        export_env("KEY1", "value1")
        export_env("KEY2", "value2")
        export_env("KEY3", "value3")
        content = mock_github_env.read_text()
        lines = content.strip().split("\n")
        assert "KEY1=value1" in lines
        assert "KEY2=value2" in lines
        assert "KEY3=value3" in lines

    def test_export_env_github_output(self, mock_github_output):
        """Test exporting to GITHUB_OUTPUT file."""
        export_env("OUTPUT_KEY", "output_value", output_dests=["GITHUB_OUTPUT"])
        content = mock_github_output.read_text()
        assert "OUTPUT_KEY=output_value\n" in content

    def test_export_env_both_destinations(self, mock_github_env, mock_github_output):
        """Test exporting to both GITHUB_ENV and GITHUB_OUTPUT."""
        export_env(
            "SHARED_KEY",
            "shared_value",
            output_dests=["GITHUB_ENV", "GITHUB_OUTPUT"],
        )
        env_content = mock_github_env.read_text()
        output_content = mock_github_output.read_text()
        assert "SHARED_KEY=shared_value\n" in env_content
        assert "SHARED_KEY=shared_value\n" in output_content

    def test_export_env_output_dests_stdout(self, clean_env, capsys):
        """Test exporting to stdout when output_dests specified but env vars not set."""
        export_env("STDOUT_KEY", "stdout_value", output_dests=["GITHUB_ENV"])
        captured = capsys.readouterr()
        assert captured.out == "STDOUT_KEY=stdout_value\n"

    def test_export_env_empty_key(self):
        """Test that exporting with empty key raises ValueError."""
        with pytest.raises(
            ValueError, match="Environment variable key cannot be empty"
        ):
            export_env("", "value")

    def test_export_env_invalid_control_characters(self):
        """Test that exporting with invalid control characters in key raises ValueError."""
        # Test with newline character
        with pytest.raises(ValueError, match="Keys cannot contain control characters"):
            export_env("KEY\nWITH\nNEWLINE", "value")

        # Test with null byte
        with pytest.raises(ValueError, match="Keys cannot contain control characters"):
            export_env("KEY\x00WITH_NULL", "value")

    def test_export_env_github_output_stdout(self, clean_env, capsys):
        """Test exporting to stdout when GITHUB_OUTPUT is specified but env var not set."""
        export_env("OUTPUT_KEY", "output_value", output_dests=["GITHUB_OUTPUT"])
        captured = capsys.readouterr()
        assert captured.out == "OUTPUT_KEY=output_value\n"

    def test_export_env_github_env_preserve_existing(
        self, mock_github_env, monkeypatch
    ):
        """Test that existing environment variables are preserved when using GITHUB_ENV destination."""
        monkeypatch.setenv("EXISTING_KEY", "existing_value")
        export_env(
            "EXISTING_KEY",
            "new_value",
            output_dests=["GITHUB_ENV"],
            preserve_existing=True,
        )
        # File might not exist if nothing was written
        if mock_github_env.exists():
            content = mock_github_env.read_text()
            assert "EXISTING_KEY" not in content  # Should not write
        else:
            # File doesn't exist, which is correct - nothing was written
            assert True

    def test_export_env_github_output_multiline(self, mock_github_output):
        """Test exporting multiline values to GITHUB_OUTPUT using delimiter format."""
        multiline_value = "line1\nline2\nline3"
        export_env("MULTILINE_KEY", multiline_value, output_dests=["GITHUB_OUTPUT"])
        content = mock_github_output.read_text()
        # Should use delimiter format: key<<delimiter\nvalue\ndelimiter
        assert "MULTILINE_KEY<<" in content
        assert "line1\nline2\nline3" in content
        # Check that it ends with delimiter
        lines = content.strip().split("\n")
        assert len(lines) >= 3  # key<<delimiter, value lines, delimiter

    def test_export_env_github_output_multiline_with_carriage_return(
        self, mock_github_output
    ):
        """Test exporting values with carriage return to GITHUB_OUTPUT using delimiter format."""
        value_with_cr = "line1\rline2\r\nline3"
        export_env("CR_KEY", value_with_cr, output_dests=["GITHUB_OUTPUT"])
        content = mock_github_output.read_text()
        # Should use delimiter format
        assert "CR_KEY<<" in content
        assert "line1" in content
        assert "line2" in content
        assert "line3" in content

    def test_export_env_github_output_multiline_no_trailing_newline(
        self, mock_github_output
    ):
        """Test exporting multiline value without trailing newline to GITHUB_OUTPUT."""
        multiline_value = "line1\nline2"  # No trailing newline
        export_env("MULTILINE_KEY", multiline_value, output_dests=["GITHUB_OUTPUT"])
        content = mock_github_output.read_text()
        # Should use delimiter format and add newline if value doesn't end with one
        assert "MULTILINE_KEY<<" in content
        assert "line1\nline2" in content

    def test_export_env_backward_compat_preserve_existing(
        self, mock_github_env, monkeypatch
    ):
        """Test that existing environment variables are preserved in backward compatibility path."""
        monkeypatch.setenv("EXISTING_KEY", "existing_value")
        # No output_dests specified, should use backward compatibility path
        export_env("EXISTING_KEY", "new_value", preserve_existing=True)
        # File might not exist if nothing was written
        if mock_github_env.exists():
            content = mock_github_env.read_text()
            assert "EXISTING_KEY" not in content  # Should not write
        else:
            # File doesn't exist, which is correct - nothing was written
            assert True
