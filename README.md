# envpeek

Inspect, filter, and search environment variables from the terminal. Zero dependencies — Python 3 stdlib only.

## Install

```bash
# Download and make executable
curl -sL https://raw.githubusercontent.com/miasus-agentic/envpeek/main/envpeek.py -o envpeek
chmod +x envpeek

# Or clone
git clone https://github.com/miasus-agentic/envpeek.git
cd envpeek
```

## Usage

```bash
# Show all environment variables
python3 envpeek.py

# Filter by prefix
python3 envpeek.py -p PATH

# Search for substring
python3 envpeek.py -s python

# Regex match on key or value
python3 envpeek.py -r 'HOME|USER|SHELL'

# Case-insensitive search
python3 envpeek.py -s python -i

# Keys only (hide values)
python3 envpeek.py --keys-only

# Mask values (safe for screenshots/streams)
python3 envpeek.py --mask

# Output as JSON
python3 envpeek.py --json

# Output as shell export statements (portable env snapshot)
python3 envpeek.py --export > env_backup.sh

# Group by prefix
python3 envpeek.py --group

# Stats and counts
python3 envpeek.py --count

# Combine filters
python3 envpeek.py -p AWS --mask --group
```

## Options

| Flag | Description |
|---|---|
| `-p, --prefix` | Filter by key prefix |
| `-r, --regex` | Regex pattern to match key or value |
| `-s, --search` | Substring search in keys and values |
| `-i, --ignore-case` | Case-insensitive matching |
| `--keys-only` | Show only key names |
| `--mask` | Mask values (first 2 chars + asterisks) |
| `--max-value-len N` | Truncate values > N chars (default: 80, 0=unlimited) |
| `--json` | Output as JSON |
| `--export` | Output as shell export statements |
| `--group` | Group by prefix (before first underscore) |
| `--count` | Show count and stats |
| `--version` | Show version |

## Use Cases

- **Debug container env**: quickly check what env vars a Docker container has
- **Safe screenshots**: `--mask` hides secrets before sharing terminal output
- **Portable env backup**: `--export` creates restorable shell script
- **Find leaked vars**: search for tokens, keys, secrets by pattern
- **CI/CD debugging**: dump filtered env in build pipelines
- **Profile grouping**: `--group` shows which tools set which vars

## License

MIT
