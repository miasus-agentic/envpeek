# envpeek

Safely inspect environment variables from the terminal. Groups by prefix, masks secrets, and supports filtering.

## Features

- 🔒 **Secret masking** — automatically detects and masks values that look like API keys, tokens, passwords
- 📂 **Prefix grouping** — organizes variables by prefix (e.g., `AWS_*`, `DOCKER_*`, `NODE_*`)
- 🔍 **Filtering** — search for variables by name pattern
- 🎨 **Colorized output** — easy to scan in the terminal
- 📋 **Export mode** — output as sanitized `.env` format for sharing

## Installation

```bash
pip install envpeek
```

Or run directly:

```bash
python envpeek.py
```

## Usage

```bash
# Show all variables, grouped and masked
envpeek

# Filter by prefix
envpeek --filter AWS

# Show only suspected secrets (masked)
envpeek --secrets-only

# Show full values (no masking)
envpeek --no-mask

# Export as sanitized .env format
envpeek --export > safe-env.txt

# Search by name pattern
envpeek --search database
```

## Example Output

```
── AWS (3 variables) ──────────────────
  AWS_ACCESS_KEY_ID      = AKIA***REDACTED
  AWS_DEFAULT_REGION     = us-east-1
  AWS_SECRET_ACCESS_KEY  = ***REDACTED (suspected secret)

── NODE (2 variables) ─────────────────
  NODE_ENV               = production
  NODE_PATH              = /usr/local/lib/node_modules

── DATABASE (1 variable) ──────────────
  DATABASE_URL           = ***REDACTED (suspected secret)
```

## Secret Detection

Values are flagged as secrets if they match patterns for:
- API keys and tokens (length > 20, alphanumeric)
- Variables with names containing `KEY`, `SECRET`, `TOKEN`, `PASSWORD`, `CREDENTIAL`
- Base64-encoded strings
- URLs with embedded credentials

## License

MIT
