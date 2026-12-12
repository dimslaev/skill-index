# Freehand

Run from the repo root. Link each skill and `/index`:

```sh
mkdir -p ~/.freehand/skills ~/.freehand/commands
for s in "$PWD"/skills/*/; do ln -sfn "$s" ~/.freehand/skills/"$(basename "$s")"; done
ln -sfn "$PWD/harness/freehand/commands/index.md" ~/.freehand/commands/index.md
```

Rerun the loop after adding a skill. After removing one, clear the dead links:

```sh
find -L ~/.freehand/skills -maxdepth 1 -type l -delete
```
