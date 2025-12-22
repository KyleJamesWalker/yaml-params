"""Entrypoint for the GitHub Action to export YAML settings to environment variables."""

import argparse
import json
import os
import sys
from typing import List, Optional

from yaml_params.config import Config
from yaml_params.processor import process_and_export


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Export YAML settings to GitHub environment variables"
    )
    parser.add_argument(
        "--defaults",
        type=str,
        default=None,
        help="Path to defaults YAML file, YAML content string, or 'None' to skip",
    )
    parser.add_argument(
        "--settings",
        type=str,
        default=None,
        help="Path to settings YAML file, YAML content string, or 'None' to skip",
    )
    parser.add_argument(
        "--separator",
        type=str,
        default="_",
        help="Separator to use between keys (default: '_')",
    )
    parser.add_argument(
        "--prefix",
        type=str,
        default="",
        help="Prefix to use for keys (default: '')",
    )
    parser.add_argument(
        "--suffix",
        type=str,
        default="",
        help="Suffix to use for keys (default: '')",
    )
    parser.add_argument(
        "--uppercase",
        action="store_true",
        help="Convert keys to uppercase",
    )
    parser.add_argument(
        "--lowercase",
        action="store_true",
        help="Convert keys to lowercase",
    )
    parser.add_argument(
        "--required-keys",
        type=str,
        default=None,
        help="Comma-separated list of keys that must exist in environment or settings "
        "(after transformation). Keys should be specified in their final form.",
    )
    parser.add_argument(
        "--output-dests",
        type=str,
        default=None,
        help="Comma-separated list of output destinations. Options: GITHUB_ENV, GITHUB_OUTPUT. "
        "Default: GITHUB_ENV",
    )
    return parser.parse_args()


def args_to_config(args: argparse.Namespace) -> Config:
    """Convert parsed arguments to Config object.

    Args:
        args: Parsed command-line arguments

    Returns:
        Config object
    """
    # Parse comma-separated required keys
    required_keys: Optional[List[str]] = None
    if args.required_keys:
        required_keys = [
            key.strip() for key in args.required_keys.split(",") if key.strip()
        ]

    # Parse comma-separated output destinations
    output_dests: Optional[List[str]] = None
    if args.output_dests:
        output_dests = [
            dest.strip().upper()
            for dest in args.output_dests.split(",")
            if dest.strip()
        ]

    return Config(
        defaults=args.defaults,
        settings=args.settings,
        separator=args.separator,
        prefix=args.prefix,
        suffix=args.suffix,
        uppercase=args.uppercase,
        lowercase=args.lowercase,
        required_keys=required_keys,
        output_dests=output_dests,
    )


def main() -> None:
    """Main entry point for the script."""
    try:
        args = parse_args()
        config = args_to_config(args)
        transformed_settings = process_and_export(config)

        # Write results as JSON to GITHUB_OUTPUT if GITHUB_OUTPUT is in output_dests
        if config.output_dests and "GITHUB_OUTPUT" in config.output_dests:
            github_output = os.getenv("GITHUB_OUTPUT")
            if github_output:
                # Convert all values to strings for JSON serialization
                # (JSON requires string keys and values)
                # Use environment variable value if it exists (preserve_existing behavior),
                # otherwise use the YAML value
                results_dict = {
                    k: str(os.environ.get(k, v))
                    for k, v in transformed_settings.items()
                }
                results_json = json.dumps(results_dict)
                # Write to GITHUB_OUTPUT using delimiter format for multiline safety
                import secrets

                delimiter = secrets.token_hex(16)
                with open(github_output, "a", encoding="utf-8") as output_file:
                    output_file.write(f"results<<{delimiter}\n")
                    output_file.write(results_json)
                    output_file.write(f"\n{delimiter}\n")
                    output_file.flush()
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
