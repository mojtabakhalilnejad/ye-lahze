# Public engine snapshot

Makes a clean copy of the engine for a public repository. It never pushes.

```sh
python3 -m unittest discover -s tools/public_snapshot -v   # needs dart for the last test
python3 tools/public_snapshot/snapshot.py --ref <reviewed commit> --out /tmp/engine
```

`allowlist.txt` is the whole list of published files. The script refuses to build when a file under `packages/stage_contract/` or `app/` is missing from it, when a private source it compares against is gone, or when the scan finds private text, ids, tokens, private links or a binary whose sha256 is not pinned in `allowlist.txt`.

The scan is a safety net, not a proof: a paraphrased answer or a code comment in new words passes it. Read the diff of the snapshot before publishing.

Private level files kept outside the paths in `PRIVATE` must be added there or passed with `--private`. Levels that live on another branch are compared with `--private-ref <commit>`; always pass the newest level commit before publishing.

## Updating the public repository

Pass `--parent <published sha> --parent-repo <url or bundle>`, so the new commit is a child of the published one and the push is a plain fast-forward.

## Publishing, only after review and the owner's approval

1. The owner creates an empty public repository `ye-lahze-engine` (no README, licence or .gitignore) and gives the Claude GitHub App access to it.
2. Build from the reviewed commit and check that the snapshot SHA equals the reviewed one.
3. `git -C /tmp/engine push <url of the new repository> main`
