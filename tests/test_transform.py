"""Tests for key transformation functionality."""

from yaml_params.transform import flatten_dict, reverse_transform_key, transform_keys


class TestFlattenDict:
    """Test cases for flatten_dict function."""

    def test_flatten_dict_simple(self):
        """Test flattening a simple dictionary."""
        d = {"foo": "bar", "baz": "qux"}
        result = flatten_dict(d)
        assert result == {"foo": "bar", "baz": "qux"}

    def test_flatten_dict_nested(self):
        """Test flattening a nested dictionary."""
        d = {"foo": "bar", "baz": {"a": 1, "b": 2}}
        result = flatten_dict(d)
        assert result == {"foo": "bar", "baz_a": 1, "baz_b": 2}

    def test_flatten_dict_deeply_nested(self):
        """Test flattening a deeply nested dictionary."""
        d = {"a": {"b": {"c": {"d": "value"}}}}
        result = flatten_dict(d)
        assert result == {"a_b_c_d": "value"}

    def test_flatten_dict_custom_separator(self):
        """Test flattening with custom separator."""
        d = {"foo": {"bar": "baz"}}
        result = flatten_dict(d, sep=".")
        assert result == {"foo.bar": "baz"}

    def test_flatten_dict_empty(self):
        """Test flattening an empty dictionary."""
        result = flatten_dict({})
        assert result == {}

    def test_flatten_dict_with_none_values(self):
        """Test flattening dictionary with None values."""
        d = {"foo": None, "bar": {"baz": None}}
        result = flatten_dict(d)
        assert result == {"foo": None, "bar_baz": None}

    def test_flatten_dict_mixed_types(self):
        """Test flattening dictionary with mixed value types."""
        d = {
            "string": "value",
            "number": 42,
            "boolean": True,
            "nested": {"key": "value"},
            "list": [1, 2, 3],
        }
        result = flatten_dict(d)
        assert result["string"] == "value"
        assert result["number"] == 42
        assert result["boolean"] is True
        assert result["nested_key"] == "value"
        assert result["list"] == [1, 2, 3]  # Lists are not flattened


class TestTransformKeys:
    """Test cases for transform_keys function."""

    def test_transform_keys_no_transformation(self):
        """Test transform_keys with no transformations."""
        d = {"foo": "bar", "baz": "qux"}
        result = transform_keys(d)
        assert result == {"foo": "bar", "baz": "qux"}

    def test_transform_keys_prefix(self):
        """Test transform_keys with prefix."""
        d = {"foo": "bar"}
        result = transform_keys(d, prefix="MY_")
        assert result == {"MY_foo": "bar"}

    def test_transform_keys_suffix(self):
        """Test transform_keys with suffix."""
        d = {"foo": "bar"}
        result = transform_keys(d, suffix="_VAR")
        assert result == {"foo_VAR": "bar"}

    def test_transform_keys_prefix_and_suffix(self):
        """Test transform_keys with both prefix and suffix."""
        d = {"foo": "bar"}
        result = transform_keys(d, prefix="MY_", suffix="_VAR")
        assert result == {"MY_foo_VAR": "bar"}

    def test_transform_keys_uppercase(self):
        """Test transform_keys with uppercase conversion."""
        d = {"foo": "bar", "baz": "qux"}
        result = transform_keys(d, uppercase=True)
        assert result == {"FOO": "bar", "BAZ": "qux"}

    def test_transform_keys_lowercase(self):
        """Test transform_keys with lowercase conversion."""
        d = {"FOO": "bar", "BAZ": "qux"}
        result = transform_keys(d, lowercase=True)
        assert result == {"foo": "bar", "baz": "qux"}

    def test_transform_keys_prefix_uppercase(self):
        """Test transform_keys with prefix and uppercase."""
        d = {"foo": "bar"}
        result = transform_keys(d, prefix="MY_", uppercase=True)
        assert result == {"MY_FOO": "bar"}

    def test_transform_keys_all_transformations(self):
        """Test transform_keys with all transformations."""
        d = {"foo": "bar"}
        result = transform_keys(d, prefix="MY_", suffix="_VAR", uppercase=True)
        assert result == {"MY_FOO_VAR": "bar"}

    def test_transform_keys_empty_dict(self):
        """Test transform_keys with empty dictionary."""
        result = transform_keys({}, prefix="PREFIX_", uppercase=True)
        assert result == {}


class TestReverseTransformKey:
    """Test cases for reverse_transform_key function."""

    def test_reverse_transform_key_no_transformation(self):
        """Test reverse_transform_key with no transformations."""
        result = reverse_transform_key("foo")
        assert result == "foo"

    def test_reverse_transform_key_prefix(self):
        """Test reverse_transform_key with prefix."""
        result = reverse_transform_key("MY_foo", prefix="MY_")
        assert result == "foo"

    def test_reverse_transform_key_suffix(self):
        """Test reverse_transform_key with suffix."""
        result = reverse_transform_key("foo_VAR", suffix="_VAR")
        assert result == "foo"

    def test_reverse_transform_key_uppercase(self):
        """Test reverse_transform_key with uppercase."""
        result = reverse_transform_key("FOO", uppercase=True)
        assert result == "foo"

    def test_reverse_transform_key_lowercase(self):
        """Test reverse_transform_key with lowercase."""
        result = reverse_transform_key("foo", lowercase=True)
        assert result == "FOO"

    def test_reverse_transform_key_all_transformations(self):
        """Test reverse_transform_key with all transformations."""
        result = reverse_transform_key(
            "MY_FOO_VAR", prefix="MY_", suffix="_VAR", uppercase=True
        )
        # After removing prefix MY_ and suffix _VAR, we get FOO, then lowercase gives foo
        assert result == "foo"

    def test_reverse_transform_key_round_trip(self):
        """Test that reverse transform works correctly with forward transform."""
        # Start with original key
        original = "foo_bar"
        # Apply transformations: prefix -> suffix -> uppercase
        # MY_foo_bar -> MY_foo_bar_VAR -> MY_FOO_BAR_VAR
        transformed = "MY_FOO_BAR_VAR"
        # Reverse: remove prefix MY_, remove suffix _VAR, lowercase -> foo_bar
        reversed_key = reverse_transform_key(
            transformed, prefix="MY_", suffix="_VAR", uppercase=True
        )
        assert reversed_key == original
