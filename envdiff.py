#!/usr/bin/env python3
"""envdiff — Compare environment variables between files or snapshots.

Usage:
    envdiff FILE1 FILE2              Compare two env files
    envdiff --snap FILE              Snapshot current env to file
    envdiff --snap FILE1 --diff FILE2  Snapshot current env and diff against FILE2
    envdiff FILE1 FILE2 --only-diff  Show only differences
    envdiff FILE1 FILE2 --json       JSON output
    envdiff FILE1 FILE2 --filter KEY Filter by key substring

Env files: one VAR=VALUE per line (# comments and blank lines ignored).
Generate with: env | sort > env.txt
"""

import argparse
import json
import os
import sys


def parse_env_file(path):
    """Parse env file into dict. Handles KEY=VALUE, comments, blank lines."""
    env = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                env[key.strip()] = value.strip()
    return env


def snapshot_env(path):
    """Write current environment to file."""
    with open(path, "w") as f:
        for key in sorted(os.environ):
            f.write(f"{key}={os.environ[key]}\n")
    print(f"✅ Saved {len(os.environ)} vars to {path}")


def diff_envs(env1, env2, name1="FILE1", name2="FILE2"):
    """Compare two env dicts. Returns structured diff."""
    all_keys = sorted(set(env1) | set(env2))
    added = {}      # in env2 only
    removed = {}    # in env1 only
    changed = {}    # different values
    same = {}       # identical

    for key in all_keys:
        in1 = key in env1
        in2 = key in env2
        if in1 and not in2:
            removed[key] = env1[key]
        elif in2 and not in1:
            added[key] = env2[key]
        elif env1[key] != env2[key]:
            changed[key] = {"from": env1[key], "to": env2[key]}
        else:
            same[key] = env1[key]

    return {"added": added, "removed": removed, "changed": changed, "same": same}


def truncate(s, max_len=60):
    """Truncate long values."""
    if len(s) <= max_len:
        return s
    return s[:max_len - 3] + "..."


def print_diff(result, name1, name2, only_diff=False, key_filter=None):
    """Pretty-print diff results."""
    added = result["added"]
    removed = result["removed"]
    changed = result["changed"]
    same = result["same"]

    if key_filter:
        kf = key_filter.upper()
        added = {k: v for k, v in added.items() if kf in k.upper()}
        removed = {k: v for k, v in removed.items() if kf in k.upper()}
        changed = {k: v for k, v in changed.items() if kf in k.upper()}
        same = {k: v for k, v in same.items() if kf in k.upper()}

    total_diff = len(added) + len(removed) + len(changed)

    if removed:
        print(f"\n🔴 Only in {name1} ({len(removed)}):")
        for k in sorted(removed):
            print(f"  - {k}={truncate(removed[k])}")

    if added:
        print(f"\n🟢 Only in {name2} ({len(added)}):")
        for k in sorted(added):
            print(f"  + {k}={truncate(added[k])}")

    if changed:
        print(f"\n🟡 Changed ({len(changed)}):")
        for k in sorted(changed):
            print(f"  ~ {k}")
            print(f"    {name1}: {truncate(changed[k]['from'])}")
            print(f"    {name2}: {truncate(changed[k]['to'])}")

    if not only_diff and same:
        print(f"\n⚪ Identical ({len(same)})")

    if total_diff == 0:
        print("\n✅ Environments are identical!")
    else:
        print(f"\n📊 Summary: {len(added)} added, {len(removed)} removed, {len(changed)} changed, {len(same)} identical")


def main():
    parser = argparse.ArgumentParser(description="Compare environment variables")
    parser.add_argument("files", nargs="*", help="Env files to compare")
    parser.add_argument("--snap", metavar="FILE", help="Snapshot current env to file")
    parser.add_argument("--diff", metavar="FILE", help="Diff snapshot against this file")
    parser.add_argument("--only-diff", action="store_true", help="Show only differences")
    parser.add_argument("--json", action="store_true", dest="as_json", help="JSON output")
    parser.add_argument("--filter", metavar="KEY", help="Filter by key substring")
    parser.add_argument("--path-diff", action="store_true", help="Special diff for PATH-like vars")
    args = parser.parse_args()

    # Snapshot mode
    if args.snap:
        snapshot_env(args.snap)
        if args.diff:
            env1 = parse_env_file(args.snap)
            env2 = parse_env_file(args.diff)
            result = diff_envs(env1, env2, args.snap, args.diff)
            if args.as_json:
                print(json.dumps(result, indent=2))
            else:
                print_diff(result, args.snap, args.diff, args.only_diff, args.filter)
        return

    # Compare mode
    if len(args.files) != 2:
        parser.print_help()
        sys.exit(1)

    f1, f2 = args.files
    env1 = parse_env_file(f1)
    env2 = parse_env_file(f2)
    result = diff_envs(env1, env2, f1, f2)

    if args.path_diff:
        # Special handling for PATH-like variables
        for key in list(result["changed"]):
            v1 = result["changed"][key]["from"]
            v2 = result["changed"][key]["to"]
            if ":" in v1 and ":" in v2:
                paths1 = set(v1.split(":"))
                paths2 = set(v2.split(":"))
                only1 = paths1 - paths2
                only2 = paths2 - paths1
                result["changed"][key]["paths_removed"] = sorted(only1)
                result["changed"][key]["paths_added"] = sorted(only2)

    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print_diff(result, f1, f2, args.only_diff, args.filter)


if __name__ == "__main__":
    main()
