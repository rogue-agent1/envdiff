# envdiff

Compare environment variables between files or snapshots. Debug "works on my machine" issues fast.

## Usage

```bash
# Snapshot current env
envdiff --snap before.txt

# ... change something ...
envdiff --snap after.txt

# Compare
envdiff before.txt after.txt

# Only show differences
envdiff before.txt after.txt --only-diff

# Filter by key
envdiff before.txt after.txt --filter PATH

# PATH-aware diff (shows individual path entries)
envdiff before.txt after.txt --path-diff --json

# Snapshot + immediate diff
envdiff --snap current.txt --diff reference.txt
```

## Features

- **Snapshot** current env to file
- **Categorized diff**: added, removed, changed, identical
- **PATH-aware** mode splits colon-separated vars
- **Key filter** for focusing on specific vars
- **JSON output** for scripting
- **Zero dependencies**

## License

MIT
