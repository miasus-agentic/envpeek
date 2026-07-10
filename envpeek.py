#!/usr/bin/env python3
"""envpeek - Inspect, filter, and search environment variables from the terminal."""

import argparse
import json
import os
import re
from collections import defaultdict

__version__ = "1.0.0"


def get_vars(prefix=None, pattern=None, case_insensitive=False):
    """Get filtered environment variables."""
    env = dict(os.environ)
    results = {}
    flags = re.IGNORECASE if case_insensitive else 0

    for key, value in sorted(env.items()):
        if prefix and not key.startswith(prefix):
            continue
        if pattern:
            regex = re.compile(pattern, flags)
            if not regex.search(key) and not regex.search(value):
                continue
        results[key] = value
    return results


def format_table(vars_dict, show_values=True, mask=False, max_value_len=80):
    """Format env vars as aligned table."""
    if not vars_dict:
        return "  (no matches)"

    max_key = max(len(k) for k in vars_dict)
    lines = []
    for key in sorted(vars_dict):
        val = vars_dict[key]
        if mask:
            val = val[:2] + "*" * (len(val) - 2) if len(val) > 2 else "***"
        elif max_value_len and len(val) > max_value_len:
            val = val[:max_value_len] + "..."
        if show_values:
            lines.append(f"  {key:<{max_key}} = {val}")
        else:
            lines.append(f"  {key}")
    return "\n".join(lines)


def format_json(vars_dict):
    """Format env vars as JSON."""
    return json.dumps(vars_dict, indent=2, sort_keys=True)


def format_export(vars_dict):
    """Format as shell export statements."""
    lines = []
    for key in sorted(vars_dict):
        val = vars_dict[key].replace("'", "'\\''")
        lines.append(f"export {key}='{val}'")
    return "\n".join(lines)


def group_vars(vars_dict):
    """Group env vars by prefix (before first underscore)."""
    groups = defaultdict(dict)
    for key, value in vars_dict.items():
        grp = key.split("_")[0] if "_" in key else "(no prefix)"
        groups[grp][key] = value
    return dict(sorted(groups.items()))


def count_vars(vars_dict):
    """Count and categorize env vars."""
    total = len(vars_dict)
    total_size = sum(len(k) + len(v) for k, v in vars_dict.items())
    empty = sum(1 for v in vars_dict.values() if not v)
    longest_key = max(vars_dict.keys(), key=len) if vars_dict else "N/A"
    longest_val_key = max(vars_dict.keys(), key=lambda k: len(vars_dict[k])) if vars_dict else "N/A"
    return {
        "total": total,
        "empty": empty,
        "total_size_bytes": total_size,
        "longest_key": longest_key,
        "longest_value_key": longest_val_key,
    }


def main():
    parser = argparse.ArgumentParser(
        prog="envpeek",
        description="Inspect, filter, and search environment variables.",
        epilog=(
            "Examples:\n"
            "  envpeek                       # show all env vars\n"
            "  envpeek -p PATH               # vars starting with PATH\n"
            "  envpeek -r 'HOME|USER'        # regex match on key or value\n"
            "  envpeek -s python             # search for 'python' anywhere\n"
            "  envpeek --json                # output as JSON\n"
            "  envpeek --group               # group by prefix\n"
            "  envpeek --mask                # mask values (safe for screenshots)\n"
            "  envpeek --count               # stats about env vars\n"
            "  envpeek --export              # output as shell export statements"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-p", "--prefix", help="Filter by key prefix (e.g. PATH, HOME)")
    parser.add_argument("-r", "--regex", help="Regex pattern to match key or value")
    parser.add_argument("-s", "--search", help="Substring search in keys and values")
    parser.add_argument("-i", "--ignore-case", action="store_true", help="Case-insensitive matching")
    parser.add_argument("--keys-only", action="store_true", help="Show only key names, no values")
    parser.add_argument("--mask", action="store_true", help="Mask values (first 2 chars + asterisks)")
    parser.add_argument("--max-value-len", type=int, default=80, help="Truncate values > N chars (0=unlimited)")
    parser.add_argument("--json", action="store_true", dest="json_out", help="Output as JSON")
    parser.add_argument("--export", action="store_true", help="Output as shell export statements")
    parser.add_argument("--group", action="store_true", help="Group by prefix (before first underscore)")
    parser.add_argument("--count", action="store_true", help="Show count and stats")
    parser.add_argument("--version", action="version", version=f"envpeek {__version__}")

    args = parser.parse_args()

    pattern = args.regex
    if args.search:
        pattern = re.escape(args.search)

    max_val = args.max_value_len if args.max_value_len > 0 else None
    vars_dict = get_vars(prefix=args.prefix, pattern=pattern, case_insensitive=args.ignore_case)

    if args.count:
        stats = count_vars(vars_dict)
        print(f"Total variables:  {stats['total']}")
        print(f"Empty variables:  {stats['empty']}")
        print(f"Total size:       {stats['total_size_bytes']} bytes")
        print(f"Longest key:      {stats['longest_key']}")
        print(f"Longest value:    {stats['longest_value_key']}")
        return

    if args.json_out:
        print(format_json(vars_dict))
        return

    if args.export:
        print(format_export(vars_dict))
        return

    if args.group:
        groups = group_vars(vars_dict)
        for grp, grp_vars in groups.items():
            print(f"\n[{grp}] ({len(grp_vars)} vars)")
            print(format_table(grp_vars, show_values=not args.keys_only,
                               mask=args.mask, max_value_len=max_val))
        print(f"\nTotal: {len(vars_dict)} variables in {len(groups)} groups")
        return

    if args.prefix:
        print(f"Prefix: {args.prefix}*")
    if pattern:
        print(f"Pattern: {pattern}")
    print()
    print(format_table(vars_dict, show_values=not args.keys_only,
                       mask=args.mask, max_value_len=max_val))
    print(f"\n({len(vars_dict)} variables)")


if __name__ == "__main__":
    main()
