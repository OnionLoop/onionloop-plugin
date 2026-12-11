# Packaging

This repo holds both a Claude plugin and a ChatGPT/Codex plugin, in separate
folders, because Anthropic's directory scans every file in the folder it is
given and refuses the ChatGPT files:

| App | Folder | Manifest | MCP config |
| --- | --- | --- | --- |
| Claude (chat, Cowork, Claude Code) | `claude/` | `claude/.claude-plugin/plugin.json` | `claude/.mcp.json` |
| ChatGPT / Codex | `chatgpt/` | `chatgpt/plugin.json` | `chatgpt/mcp.json` |

The skill lives once, in `claude/skills/`; the ChatGPT build copies it into the
ZIP. `.claude-plugin/marketplace.json` at the top lists the plugin in `./claude`.
Keep `version` the same in both manifests and the marketplace, and raise it on
every release.

## Claude

Anthropic's directory reads this folder straight from GitHub, so the repo
(`OnionLoop/onionloop-plugin`) must be public. `.claude-plugin/marketplace.json`
makes the repo its own marketplace, so users can install with
`/plugin install onionloop --marketplace OnionLoop/onionloop-plugin`; keep its
`version` in step with the manifests. Validate with
`claude plugin validate ./claude`, then submit at https://claude.ai/directory/manage
(Plugin bundle) with the `claude` folder as the plugin's path. Submit https://mcp.onionloop.com/mcp separately as an MCP connector.

### Directory text rules

The directory's automatic policy check refuses a version whose files in
`claude/` contain web addresses (including bare domains and email addresses),
install or shell commands, package manager names, variables such as `$TOKEN`,
or names of settings and agent files. Keep addresses only in link fields
(`homepage`, `url` and the listing URL fields) of the manifest and MCP config.
The skill text must not link anywhere; the connector's own instructions point
agents at the full guide. The top-level README is outside `claude/` and is not
checked.

## ChatGPT

From `ultimo/`, build with Python 3 and either PyYAML or Ruby's YAML library:

```sh
python3 plugin/chatgpt/scripts/package_plugin.py
python3 plugin/chatgpt/scripts/package_plugin.py --ready
```

The first command validates package structure and writes
`build/plugins/onionloop-public-<version>.zip`. It also reports unfinished review work.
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
