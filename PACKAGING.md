# Packaging

This folder is both a ChatGPT/Codex plugin and a Claude plugin. They share
`skills/` and `assets/`; each app has its own manifest and MCP config:

| App | Manifest | MCP config |
| --- | --- | --- |
| ChatGPT / Codex | `chatgpt/plugin.json` | `chatgpt/mcp.json` |
| Claude (chat, Cowork, Claude Code) | `.claude-plugin/plugin.json` | `.mcp.json` |

The ChatGPT files live in `chatgpt/` so that Anthropic's directory, which reads
the whole repo, sees only the Claude plugin; the build script still puts them at
the root of the ZIP. Keep `version` the same in both manifests and raise it on every release.

## Claude

Anthropic's directory reads this folder straight from GitHub, so the repo
(`OnionLoop/onionloop-plugin`) must be public. `.claude-plugin/marketplace.json`
makes the repo its own marketplace, so users can install with
`/plugin install onionloop --marketplace OnionLoop/onionloop-plugin`; keep its
`version` in step with the manifests. Validate with
`claude plugin validate ./plugin`, then submit at https://claude.ai/directory/manage
(Plugin bundle). Submit https://mcp.onionloop.com/mcp separately as an MCP connector.

## ChatGPT

From `ultimo/`, build with Python 3 and either PyYAML or Ruby's YAML library:

```sh
python3 plugin/chatgpt/scripts/package_plugin.py
python3 plugin/chatgpt/scripts/package_plugin.py --ready
```

The first command validates package structure and writes
`build/plugins/onionloop-public-1.0.6.zip`. It also reports unfinished review work.
The second refuses to package while readiness evidence is incomplete.
These checks do not replace the developer portal's validation.
Only manifests, referenced assets and skills enter the archive; scripts, review
notes, Git metadata and private backup files are excluded.

Before submission, complete the local review notes in `review/` (kept out of
Git). Do not mark evidence true until verified. Supply the verified demo URL in
the manifest, and confirm publisher, supported countries and commerce behavior.

Upload the completed ZIP at https://platform.openai.com/plugins using the
intended organization and verified developer identity. Connect and verify the
MCP domain, complete OAuth and scans, provide reviewer access in secure fields,
and review imported metadata before submitting. Submission and publication are
separate actions. Do not use the private-plugin update API for this public package.
