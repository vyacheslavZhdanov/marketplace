# marketplace

Personal Claude Code plugin marketplace.

## Setup on a new device

```bash
gh auth login --hostname github.com
/plugin marketplace add vyacheslavZhdanov/marketplace
/plugin install my-tools@zhdanov-plugins
```

## Forgejo MCP

The plugin starts the local [Forgejo MCP server](https://git.b4mad.industries/agentic-forges/forgejo-mcp) over stdio. Install the executable from the upstream release for your OS (tested with v3.6.0) and put `forgejo-mcp` on your MCP client's PATH.

On macOS or Linux, run these commands from this marketplace checkout. Replace `/path/to/project` with the working repository that contains your existing Forgejo credentials.

```sh
mkdir -p ~/.config/my-tools ~/.local/bin
ln -s /path/to/project/.secrets/forgejo.json ~/.config/my-tools/forgejo.json
ln -s "$PWD/plugins/my-tools/scripts/start-forgejo-mcp.py" ~/.local/bin/my-tools-forgejo-mcp
```

Put `~/.local/bin` on the MCP client's PATH. The launcher reads the token from the linked file and trusts `.secrets/gri-ca.pem` or the configured `ca_file`. Both MCP and the project CLI must point to the same Forgejo instance and account. On Windows, create the same config link in your user profile and put a `my-tools-forgejo-mcp.cmd` on PATH that calls `py -3 "C:\path\to\marketplace\plugins\my-tools\scripts\start-forgejo-mcp.py"`.

After loading the updated plugin, call `get_my_user_info` to verify the connection.

## Adding skills

1. Create `plugins/my-tools/skills/<skill-name>/SKILL.md`
2. Commit and push
3. On other devices: `/plugin marketplace update`
