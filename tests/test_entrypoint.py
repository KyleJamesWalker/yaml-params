"""Tests for CLI entrypoint."""

from unittest.mock import patch

import pytest

from src.entrypoint import args_to_config, main, parse_args


class TestParseArgs:
    """Test cases for parse_args function."""

    def test_parse_args_defaults(self):
        """Test parsing arguments with defaults."""
        with patch("sys.argv", ["entrypoint.py"]):
            args = parse_args()
            assert args.defaults is None
            assert args.settings is None
            assert args.separator == "_"
            assert args.prefix == ""
            assert args.suffix == ""
            assert args.uppercase is False
            assert args.lowercase is False
            assert args.required_keys is None
            assert args.output_dests is None

    def test_parse_args_all_options(self):
        """Test parsing arguments with all options."""
        with patch(
            "sys.argv",
            [
                "entrypoint.py",
                "--defaults",
                "defaults.yaml",
                "--settings",
                "settings.yaml",
                "--separator",
                ".",
                "--prefix",
                "PREFIX_",
                "--suffix",
                "_SUFFIX",
                "--uppercase",
                "--required-keys",
                "KEY1,KEY2,KEY3",
            ],
        ):
            args = parse_args()
            assert args.defaults == "defaults.yaml"
            assert args.settings == "settings.yaml"
            assert args.separator == "."
            assert args.prefix == "PREFIX_"
            assert args.suffix == "_SUFFIX"
            assert args.uppercase is True
            assert args.lowercase is False
            assert args.required_keys == "KEY1,KEY2,KEY3"

    def test_parse_args_lowercase(self):
        """Test parsing arguments with lowercase option."""
        with patch("sys.argv", ["entrypoint.py", "--lowercase"]):
            args = parse_args()
            assert args.lowercase is True


class TestArgsToConfig:
    """Test cases for args_to_config function."""

    def test_args_to_config_basic(self):
        """Test converting args to config."""
        with patch("sys.argv", ["entrypoint.py", "--defaults", "test.yaml"]):
            args = parse_args()
            config = args_to_config(args)
            assert config.defaults == "test.yaml"
            assert config.separator == "_"

    def test_args_to_config_required_keys(self):
        """Test converting args with required keys."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--required-keys", "KEY1, KEY2, KEY3"],
        ):
            args = parse_args()
            config = args_to_config(args)
            assert config.required_keys == ["KEY1", "KEY2", "KEY3"]

    def test_args_to_config_required_keys_empty(self):
        """Test converting args with empty required keys."""
        with patch("sys.argv", ["entrypoint.py", "--required-keys", ""]):
            args = parse_args()
            config = args_to_config(args)
            assert config.required_keys == []

    def test_args_to_config_required_keys_with_spaces(self):
        """Test converting args with required keys containing spaces."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--required-keys", " KEY1 , KEY2 , KEY3 "],
        ):
            args = parse_args()
            config = args_to_config(args)
            assert config.required_keys == ["KEY1", "KEY2", "KEY3"]

    def test_args_to_config_output_dests(self):
        """Test converting args with output destinations."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--output-dests", "GITHUB_ENV, GITHUB_OUTPUT"],
        ):
            args = parse_args()
            config = args_to_config(args)
            assert config.output_dests == ["GITHUB_ENV", "GITHUB_OUTPUT"]

    def test_args_to_config_output_dests_default(self):
        """Test that output_dests defaults to None (which becomes GITHUB_ENV in Config)."""
        with patch("sys.argv", ["entrypoint.py", "--defaults", "test.yaml"]):
            args = parse_args()
            config = args_to_config(args)
            assert config.output_dests == ["GITHUB_ENV"]

    def test_args_to_config_output_dests_with_spaces(self):
        """Test converting args with output destinations containing spaces."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--output-dests", " GITHUB_ENV , GITHUB_OUTPUT "],
        ):
            args = parse_args()
            config = args_to_config(args)
            assert config.output_dests == ["GITHUB_ENV", "GITHUB_OUTPUT"]


class TestMain:
    """Test cases for main function."""

    def test_main_success(self, sample_yaml_string, clean_env, capsys):
        """Test main function with successful execution."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--settings", sample_yaml_string],
        ):
            main()
            captured = capsys.readouterr()
            assert "database_host=localhost" in captured.out

    def test_main_file_not_found(self, capsys):
        """Test main function with file not found error."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--settings", "/nonexistent/file.yaml"],
        ):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert "Error:" in captured.err

    def test_main_invalid_config(self, capsys):
        """Test main function with invalid configuration."""
        with patch("sys.argv", ["entrypoint.py"]):  # No sources
            with patch("sys.exit") as mock_exit:
                main()
                captured = capsys.readouterr()
                assert "Error:" in captured.err
                mock_exit.assert_called_once_with(1)

    def test_main_invalid_yaml(self, capsys):
        """Test main function with invalid YAML."""
        with patch(
            "sys.argv",
            ["entrypoint.py", "--settings", "invalid: yaml: [unclosed"],
        ):
            with patch("sys.exit") as mock_exit:
                main()
                captured = capsys.readouterr()
                assert "Error:" in captured.err
                mock_exit.assert_called_once_with(1)

    def test_main_github_output_writing(self, sample_yaml_string, mock_github_output):
        """Test main function writes results to GITHUB_OUTPUT when specified."""
        with patch(
            "sys.argv",
            [
                "entrypoint.py",
                "--settings",
                sample_yaml_string,
                "--output-dests",
                "GITHUB_OUTPUT",
            ],
        ):
            main()
            content = mock_github_output.read_text()
            # Should write results as JSON using delimiter format
            assert "results<<" in content
            # Should contain the transformed settings as JSON
            assert "database_host" in content or '"database_host"' in content
            assert "localhost" in content

    def test_main_github_output_preserves_existing_env(
        self, mock_github_output, monkeypatch
    ):
        """Test that preserved environment variables are included in GITHUB_OUTPUT results."""
        # Set an existing environment variable
        monkeypatch.setenv("database_host", "existing_host")
        yaml_content = """
database:
  host: null
  port: 3306
"""
        with patch(
            "sys.argv",
            [
                "entrypoint.py",
                "--settings",
                yaml_content,
                "--output-dests",
                "GITHUB_OUTPUT",
            ],
        ):
            main()
            content = mock_github_output.read_text()
            # Should write results as JSON using delimiter format
            assert "results<<" in content
            # Extract the JSON content
            import json
            import re

            # Find the JSON content between the delimiter
            match = re.search(
                r"results<<[a-f0-9]+\n(.*?)\n[a-f0-9]+", content, re.DOTALL
            )
            assert match is not None
            results_json = match.group(1)
            results_dict = json.loads(results_json)
            # Should contain the preserved environment variable value, not None
            assert results_dict["database_host"] == "existing_host"
            assert results_dict["database_port"] == "3306"
