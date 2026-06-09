# Bash scripting

Start every script with `set -euo pipefail`. It exits on the first error, on
unset variables, and when any command in a pipe fails.

## Variables and quoting

Always quote expansions: `"$file"` not `$file`, otherwise names with spaces break.
`${name:-default}` gives a default when `name` is empty.

## Loops and tests

```bash
for f in *.log; do
  [ -s "$f" ] || continue   # skip empty files
  gzip "$f"
done
```

`[[ ... ]]` is the safer test in bash, it allows `&&`, pattern matching with `==`
and does not word-split.

## Cleanup

Use `trap 'rm -rf "$tmp"' EXIT` right after `tmp=$(mktemp -d)` so the temp
directory is removed even when the script fails.
