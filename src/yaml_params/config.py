"""Configuration for YAML processing and key transformation."""

from typing import List, Optional


class Config:
    """Configuration for YAML processing and key transformation."""

    def __init__(
        self,
        defaults: Optional[str] = None,
        settings: Optional[str] = None,
        separator: str = "_",
        prefix: str = "",
        suffix: str = "",
        uppercase: bool = False,
        lowercase: bool = False,
        required_keys: Optional[List[str]] = None,
        output_dests: Optional[List[str]] = None,
    ):
        """Initialize configuration.

        Args:
            defaults: Path to defaults YAML file, YAML content string, or None
            settings: Path to settings YAML file, YAML content string, or None
            separator: Separator to use between nested keys
            prefix: Prefix to add to all keys
            suffix: Suffix to add to all keys
            uppercase: Convert keys to uppercase
            lowercase: Convert keys to lowercase
            required_keys: List of keys that must exist in environment or settings
                (after transformation). Keys should be specified in their final form.
            output_dests: List of output destinations. Options: GITHUB_ENV, GITHUB_OUTPUT.
                Defaults to ['GITHUB_ENV'] if None.
        """
        self.defaults = defaults
        self.settings = settings
        self.separator = separator
        self.prefix = prefix
        self.suffix = suffix
        self.uppercase = uppercase
        self.lowercase = lowercase
        self.required_keys = required_keys or []
        self.output_dests = output_dests or ["GITHUB_ENV"]

    def validate(self) -> None:
        """Validate configuration.

        Raises:
            ValueError: If configuration is invalid
        """
        if self.uppercase and self.lowercase:
            raise ValueError(
                "Cannot use both uppercase and lowercase at the same time."
            )

        if self.defaults is None and self.settings is None:
            raise ValueError(
                "No YAML sources provided. "
                "Use --defaults and/or --settings to specify YAML files or content."
            )

        # Validate separator is a single character or empty
        if len(self.separator) > 1:
            raise ValueError(
                f"Separator must be a single character, got: '{self.separator}'"
            )

        # Validate output destinations
        valid_dests = {"GITHUB_ENV", "GITHUB_OUTPUT"}
        invalid_dests = set(self.output_dests) - valid_dests
        if invalid_dests:
            raise ValueError(
                f"Invalid output destinations: {sorted(invalid_dests)}. "
                f"Valid options are: {sorted(valid_dests)}"
            )
