# YAML Params GitHub Action

[![Test](https://github.com/KyleJamesWalker/yaml-params/actions/workflows/test-action.yaml/badge.svg)](https://github.com/KyleJamesWalker/yaml-params/actions/workflows/test-action.yaml)
[![Coverage](https://codecov.io/gh/KyleJamesWalker/yaml-params/branch/main/graph/badge.svg)](https://codecov.io/gh/KyleJamesWalker/yaml-params)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Export variables from YAML files or inline YAML content to GitHub Actions environment variables (`GITHUB_ENV`) or step outputs (`GITHUB_OUTPUT`).

This action allows you to:
- Load YAML from files or inline strings
- Flatten nested dictionaries (e.g., `{foo: {bar: baz}}` → `foo_bar=baz`)
- Transform keys with prefix, suffix, and case conversion
- Preserve existing environment variables (won't overwrite)

## Features

- **Multiple YAML Sources**: Load from defaults and settings files or inline YAML
- **Nested Dictionary Flattening**: Automatically flattens nested structures with customizable separators
- **Key Transformation**: Add prefixes, suffixes, and convert case
- **Environment Preservation**: Existing environment variables are never overwritten
- **Flexible Input**: Accept file paths or inline YAML content strings

## Usage

### Basic Example

```yaml
- name: Export YAML to environment
  uses: ./
  with:
    settings: |
      database:
        host: localhost
        port: 5432
      api:
        key: secret123
```

This will create environment variables:
- `database_host=localhost`
- `database_port=5432`
- `api_key=secret123`

### Using YAML Files

```yaml
- name: Export YAML to environment
  uses: ./
  with:
    defaults: config/defaults.yaml
    settings: config/settings.yaml
```

### Inline YAML Content

```yaml
- name: Export YAML to environment
  uses: ./
  with:
    settings: '{app_name: myapp, version: 1.0.0, features: {auth: true, cache: false}}'
```

Results in:
- `app_name=myapp`
- `version=1.0.0`
- `features_auth=true`
- `features_cache=false`

## Inputs

| Input | Description | Required | Default |
|-------|-------------|----------|---------|
| `defaults` | Path to defaults YAML file, YAML content string, or `None` to skip | No | `None` |
| `settings` | Path to settings YAML file, YAML content string, or `None` to skip | No | `None` |
| `separator` | Separator to use between nested keys | No | `_` |
| `prefix` | Prefix to add to all keys | No | `` (empty) |
| `suffix` | Suffix to add to all keys | No | `` (empty) |
| `uppercase` | Convert all keys to uppercase | No | `false` |
| `lowercase` | Convert all keys to lowercase | No | `false` |
| `required_keys` | Comma-separated list of keys that must exist in environment or settings (after transformation). Keys should be specified in their final form. | No | `` (empty) |
| `output_dests` | Comma-separated list of output destinations. Options: `GITHUB_ENV` (environment variables), `GITHUB_OUTPUT` (step outputs) | No | `GITHUB_ENV` |

**Note**: At least one of `defaults` or `settings` must be provided.

## Outputs

| Output | Description |
|--------|-------------|
| `results` | JSON object containing all exported variables. Available when `GITHUB_OUTPUT` is included in `output_dests`. Access individual values using `fromJSON(steps.<step-id>.outputs.results).<key>`. Keys match the environment variable names (e.g., `app_version`, `database_port`). |

**Example**:
```yaml
- name: Export YAML
  id: yaml-config
  uses: ./
  with:
    settings: |
      app:
        version: 2.0.0
      database:
        port: 3306
    output_dests: GITHUB_OUTPUT

- name: Use outputs
  run: |
    echo "App version: ${{ fromJSON(steps.yaml-config.outputs.results).app_version }}"
    echo "Database port: ${{ fromJSON(steps.yaml-config.outputs.results).database_port }}"
```

## Defaults and Settings Pattern

The action supports both `defaults` and `settings` inputs to enable a powerful pattern for embedding this action within other composite actions:

- **Defaults**: Set by the parent/embedding action to provide sensible default values
- **Settings**: Passed by the user's workflow to override or extend the defaults

This pattern allows you to:
1. **Embed in other actions**: A parent action can set `defaults` with common configuration
2. **User overrides**: Users can pass `settings` to customize behavior without modifying the parent action
3. **Flexible configuration**: Settings override defaults when keys conflict, but both are merged

### Example: Embedding in Another Action

**Parent Action** (`my-action/action.yml`):
```yaml
name: 'My Custom Action'
inputs:
  config:
    description: 'Additional configuration'
    required: false
runs:
  using: 'composite'
  steps:
    - name: Set default configuration
      uses: ./yaml-params-action
      with:
        defaults: |
          database:
            host: localhost
            port: 5432
            timeout: 30
          cache:
            enabled: true
        settings: ${{ inputs.config }}
```

**User's Workflow**:
```yaml
- name: Use custom action
  uses: my-org/my-action@v1
  with:
    config: |
      database:
        port: 3306  # Override default port
        ssl: true   # Add new setting
      api:
        key: secret # Add new section
```

Results in merged configuration:
- `database_host=localhost` (from defaults)
- `database_port=3306` (from settings, overrides default)
- `database_timeout=30` (from defaults)
- `database_ssl=true` (from settings)
- `cache_enabled=true` (from defaults)
- `api_key=secret` (from settings)

## Examples

### With Prefix and Uppercase

```yaml
- name: Export with prefix and uppercase
  uses: ./
  with:
    settings: |
      database:
        host: localhost
        port: 5432
    prefix: 'APP_'
    uppercase: true
```

Results in:
- `APP_DATABASE_HOST=localhost`
- `APP_DATABASE_PORT=5432`

### Custom Separator

```yaml
- name: Export with custom separator
  uses: ./
  with:
    settings: |
      server:
        api:
          endpoint: /v1
    separator: '.'
```

Results in:
- `server.api.endpoint=/v1`

### Defaults and Settings (Settings Override Defaults)

```yaml
- name: Export with defaults and settings
  uses: ./
  with:
    defaults: |
      database:
        host: localhost
        port: 5432
        ssl: true
    settings: |
      database:
        port: 3306  # Overrides default
        timeout: 30  # New setting
```

Results in:
- `database_host=localhost` (from defaults)
- `database_port=3306` (from settings, overrides defaults)
- `database_ssl=true` (from defaults)
- `database_timeout=30` (from settings)

### Preserving Existing Environment Variables

If an environment variable already exists, it will be preserved and not overwritten:

```yaml
- name: Set existing variable
  run: echo "EXISTING_VAR=preserved" >> $GITHUB_ENV

- name: Export YAML (won't overwrite existing)
  uses: ./
  with:
    settings: |
      existing_var: new_value
      new_var: value
```

Results in:
- `EXISTING_VAR=preserved` (preserved, not overwritten)
- `new_var=value` (exported)

## Advanced Examples

### Complex Nested Structure

```yaml
- name: Export complex nested YAML
  uses: ./
  with:
    settings: |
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
```

Results in:
- `app_name=myapp`
- `app_version=1.0.0`
- `app_config_database_host=db.example.com`
- `app_config_database_port=5432`
- `app_config_cache_enabled=true`
- `app_config_cache_ttl=3600`

### Using with Other Actions

```yaml
- name: Export configuration
  uses: ./
  with:
    settings: ${{ secrets.APP_CONFIG }}
    prefix: 'CONFIG_'
    uppercase: true

- name: Use exported variables
  run: |
    echo "Database host: $CONFIG_DATABASE_HOST"
    echo "API key: $CONFIG_API_KEY"
```

### Output Destinations

By default, variables are exported to `GITHUB_ENV` (environment variables). You can also export to `GITHUB_OUTPUT` (step outputs) or both:

```yaml
- name: Export to step outputs
  id: config
  uses: ./
  with:
    settings: |
      version: 1.0.0
      api_key: secret123
    output_dests: GITHUB_OUTPUT

- name: Use step outputs
  run: |
    echo "Version: ${{ fromJSON(steps.config.outputs.results).version }}"
    echo "API Key: ${{ fromJSON(steps.config.outputs.results).api_key }}"
```

**Note**: When exporting to `GITHUB_OUTPUT`, all variables are available as a JSON object in the `results` output. Use `fromJSON(steps.<step-id>.outputs.results).<key>` to access individual values. The keys match the environment variable names (e.g., `app_version`, `database_port`).

```yaml
- name: Export to both destinations
  id: config
  uses: ./
  with:
    settings: |
      version: 1.0.0
      api_key: secret123
    output_dests: GITHUB_ENV,GITHUB_OUTPUT

- name: Use as environment variable
  run: echo "Version: $version"

- name: Use as step output
  run: echo "Version: ${{ fromJSON(steps.config.outputs.results).version }}"
```

## Local Testing

You can test the action locally by running the Python script directly:

```bash
# Example Env Setup
uv venv --python python3 --clear; uv pip install -r requirements.txt -r requirements-dev.txt
source .venv/bin/activate

# Basic usage
python src/entrypoint.py --settings '{foo: bar, baz: {a: 1}}'

# With options
python src/entrypoint.py \
  --settings '{foo: bar}' \
  --prefix 'MY_' \
  --uppercase

# Using files
python src/entrypoint.py \
  --defaults defaults.yaml \
  --settings settings.yaml \
  --separator '.' \
  --prefix 'APP_'

# With output destinations (note: locally this writes to stdout)
python src/entrypoint.py \
  --settings '{version: 1.0.0, api_key: secret123}' \
  --output-dests 'GITHUB_ENV,GITHUB_OUTPUT'
```

## Behavior

1. **Loading**: YAML is loaded from files or parsed from strings. Settings override defaults when both are provided.

2. **Flattening**: Nested dictionaries are flattened with the specified separator (default: `_`).

3. **Transformation**: Keys are transformed in order: prefix → suffix → case conversion.

4. **Export**: Variables are exported to the specified output destinations (`GITHUB_ENV` for environment variables, `GITHUB_OUTPUT` for step outputs, or both). Defaults to `GITHUB_ENV`. When running locally (outside GitHub Actions), output is written to stdout.

5. **Preservation**: Existing environment variables are never overwritten. If a key already exists, it's skipped.

## Requirements

- Python 3.10+ (tested up to 3.14)
- Dependencies listed in `requirements.txt`

## Development

### Running Tests

The project uses pytest for testing. To run the test suite:

```bash
# Install development dependencies
pip install pytest pytest-cov

# Install project dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Run tests with coverage
pytest --cov=src/yaml_params --cov-report=term-missing

# Run specific test file
pytest tests/test_config.py
```

### Test Structure

The test suite is organized into:
- **Unit tests**: Test individual functions and classes in isolation
- **Integration tests**: Test complete workflows from YAML to environment variables
- **Fixtures**: Reusable test data and mock objects in `tests/conftest.py`

### Code Quality

The project uses pre-commit hooks for code quality:

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

## Troubleshooting

### Common Issues

**Issue**: `Required keys are missing or null`
- **Solution**: Ensure all required keys are provided in your YAML or exist in the environment

**Issue**: `YAML file not found`
- **Solution**: Check that the file path is correct and relative to the repository root

**Issue**: `Invalid YAML content`
- **Solution**: Validate your YAML syntax using a YAML validator

**Issue**: Variables not appearing in subsequent steps
- **Solution**: Ensure you're using the action in the same job (environment variables persist within a job)


## License

See [LICENSE](LICENSE) file for details.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes and version history.
