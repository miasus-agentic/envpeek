#!/usr/bin/env python3
"""envpeek — safely inspect environment variables with secret masking."""

import argparse
import os
import re
import sys
from collections import defaultdict

# ANSI colors
CYAN = "\033[36m"
YELLOW = "\033[33m"
RED = "\033[31m"
GREEN = "\033[32m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"

SECRET_PATTERNS = [
    re.compile(r"(?i)(key|secret|token|password|passwd|credential|auth|api)", re.IGNORECASE),
]

SECRET_VALUE_PATTERNS = [
    re.compile(r"^[A-Za-z0-9+/=_\-]{20,}$"),  # long alphanumeric (API keys)
    re.compile(r"^(ghp_|sk-|AKIA|xoxb-|xoxp-|Bearer\s)"),  # known key prefixes
    re.compile(r"^https?://[^@]+:[^@]+@"),  # URLs with embedded creds
    re.compile(r"^[A-Za-z0-9+/]{40,}={0,2}$"),  # base64 blobs
]


def looks_like_secret(name: str, value: str) -> bool:
    """Check if a variable name or value looks like a secret."""
    for pat in SECRET_PATTERNS:
        if pat.search(name):
            return True
    for pat in SECRET_VALUE_PATTERNS:
        if pat.match(value):
            return True
    return False


def mask_value(value: str) -> str:
    """Mask a secret value, showing first 3 and last 3 chars if long enough."""
    if len(value) <= 6:
        return "***"
    return f"{value[:3]}***{value[-3:]}"


def get_prefix(name: str) -> str:
    """Extract grouping prefix from variable name."""
    parts = name.split("_", 1)
    return parts[0] if len(parts) > 1 else "_OTHER"


def collect_env(filter_prefix: str = None, search: str = None):
    """Collect and group environment variables."""
    groups = defaultdict(list)
    for name, value in sorted(os.environ.items()):
        if filter_prefix and not name.startswith(filter_prefix.upper()):
            continue
        if search and search.lower() not in name.lower():
            continue
        prefix = get_prefix(name)
        groups[prefix].append((name, value))
    return dict(sorted(groups.items()))


def print_grouped(groups: dict, mask: bool = True, secrets_only: bool = False, no_color: bool = False):
    """Print environment variables grouped by prefix."""
    c = lambda code, text: f"{code}{text}{RESET}" if not no_color else text

    total = 0
    secrets = 0
    for prefix, vars_list in groups.items():
        display_vars = []
        for name, value in vars_list:
            is_secret = looks_like_secret(name, value)
            if secrets_only and not is_secret:
                continue
            display_vars.append((name, value, is_secret))
            total += 1
            if is_secret:
                secrets += 1

        if not display_vars:
            continue

        header = f" {prefix} ({len(display_vars)}) "
        width = max(40, len(header) + 10)
        print(f"\n{c(CYAN, '──' + header.ljust(width, '─'))}")

        max_name = max(len(n) for n, _, _ in display_vars)
        for name, value, is_secret in display_vars:
            if mask and is_secret:
                display = c(YELLOW, mask_value(value))
                tag = c(RED, " 🔒 secret")
            elif mask and len(value) > 80:
                display = c(DIM, value[:77] + "...")
                tag = ""
            else:
                display = c(GREEN, value)
                tag = ""
            print(f"  {c(BOLD, name.ljust(max_name))} = {display}{tag}")

    print(f"\n{c(DIM, f'Total: {total} variables, {secrets} suspected secrets')}")

    if not mask:
        print(f"{c(RED, '⚠  Values shown unmasked — be careful sharing this output!')}")


def export_env(groups: dict):
    """Export as sanitized .env format."""
    print("# envpeek sanitized export — secrets are masked")
    print(f"# Generated from {len(os.environ)} environment variables\n")
    for prefix, vars_list in groups.items():
        print(f"# --- {prefix} ---")
        for name, value in vars_list:
            if looks_like_secret(name, value):
                print(f"{name}=<REDACTED>")
            else:
                # quote values with spaces
                if " " in value or "#" in value:
                    print(f'{name}="{value}"')
                else:
                    print(f"{name}={value}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Safely inspect environment variables with secret masking.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
        "  envpeek                  # show all, grouped and masked\n"
        "  envpeek -f AWS           # filter AWS_* variables\n"
        "  envpeek -s database      # search for 'database' in names\n"
        "  envpeek --export         # sanitized .env format\n",
    )
    parser.add_argument("-f", "--filter", metavar="PREFIX", help="show only variables starting with PREFIX")
    parser.add_argument("-s", "--search", metavar="TERM", help="search variable names for TERM")
    parser.add_argument("--secrets-only", action="store_true", help="show only suspected secret variables")
    parser.add_argument("--no-mask", action="store_true", help="show full values without masking")
    parser.add_argument("--no-color", action="store_true", help="disable colorized output")
    parser.add_argument("--export", action="store_true", help="output as sanitized .env format")
    args = parser.parse_args()

    groups = collect_env(filter_prefix=args.filter, search=args.search)

    if not groups:
        print("No matching environment variables found.", file=sys.stderr)
        sys.exit(1)

    if args.export:
        export_env(groups)
    else:
        print_grouped(groups, mask=not args.no_mask, secrets_only=args.secrets_only, no_color=args.no_color)


if __name__ == "__main__":
    main()
