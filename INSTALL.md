# Install

These steps are shared by all harnesses. Where a step depends on the harness, follow the linked file:

- **Claude Code:** [.claude/INSTALL.md](.claude/INSTALL.md)
- **OpenCode:** [.opencode/INSTALL.md](.opencode/INSTALL.md)

Do the steps once for each harness you use. You need Git. The `docx` skill also needs `pandoc` — without it, step 2 skips that one skill.

> [!NOTE]
> **Agents:** install for the harness you're running in, unless the user asks otherwise. Do step 1 first. The linked files are then available in the cloned project, relative to its root.

## 1. Get this project

```bash
git clone https://github.com/zero80517/agent-tools.git "${TMPDIR:-/tmp}/agent-tools"
cd "${TMPDIR:-/tmp}/agent-tools"
```

If you already have it, run `git pull` instead.

## 2. Copy the stored skills

This copies every folder in `skills/` into the harness's global skills folder.

> [!WARNING]
> A skill folder with the same name is **deleted and replaced**, including any edits you made there. Edit DIY skills in this project, then copy them again.

Other skills in the global folder aren't touched. This also means that a skill you delete or rename here stays installed until you remove it yourself.

Get the destination from your harness file: [Claude Code](.claude/INSTALL.md#skills-folder) · [OpenCode](.opencode/INSTALL.md#skills-folder). Set it in the first line, then run the commands from the project root.

**PowerShell**

```powershell
$dest = "<skills folder>"

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force $dest | Out-Null
Get-ChildItem skills -Directory | ForEach-Object {
    $target = Join-Path $dest $_.Name
    if ($_.Name -eq "docx" -and -not (Get-Command pandoc -ErrorAction SilentlyContinue)) {
        Write-Host "Skipping docx: pandoc is required. Install it and run this step again to get the skill."
    } else {
        if (Test-Path $target) { Remove-Item $target -Recurse -Force }
        Copy-Item $_.FullName $target -Recurse
    }
}
```

**Bash**

```bash
dest="<skills folder>"

mkdir -p "$dest"
for src in skills/*/; do
    name=$(basename "$src")
    if [ "$name" = docx ] && ! command -v pandoc >/dev/null 2>&1; then
        echo "Skipping docx: pandoc is required. Install it and run this step again to get the skill."
        continue
    fi
    rm -rf "${dest:?}/$name" && cp -R "skills/$name" "$dest/$name"
done
```

## 3. Set up the VS Code MCP bridge

This connects the agent to a VS Code window you already have open.

This project ships only the skill and its Python helper, `skills/vscode-mcp/vscode-workspace.py`. The MCP server (`@vscode-mcp/vscode-mcp-server` on npm) and the VS Code extension come from upstream: [tjx666/vscode-mcp](https://github.com/tjx666/vscode-mcp).

**Extension.** Install `YuTengjing.vscode-mcp-bridge` from the Marketplace or from Open VSX, in the VS Code instance that has your project open. It needs VS Code 1.102 or newer. A folder or workspace must be open in that window; with none, the extension starts no socket and every tool call fails.

**Server.** Register the server with the harness you use. In OpenCode, add this to the `mcp` key of your global config:

```json
"mcp": {
  "vscode": {
    "type": "local",
    "enabled": true,
    "command": ["npx", "-y", "@vscode-mcp/vscode-mcp-server@latest"]
  }
}
```

In Claude Code:

```bash
claude mcp add vscode-mcp -- npx -y @vscode-mcp/vscode-mcp-server@latest
```

Upstream also covers Cursor, Codex and Gemini CLI in its [README](https://github.com/tjx666/vscode-mcp#readme).

**Troubleshooting the connection.** These are the four usual causes, in rough order of frequency: the extension is not installed in the VS Code instance that has the project open; no folder or workspace is open in that window; the extension and server versions do not match, which `health_check` reports along with the upgrade step; or the tool set was trimmed with `--disable-tools` / `--enable-tools` or with `VSCODE_MCP_DISABLED_TOOLS` / `VSCODE_MCP_ENABLED_TOOLS`.

To try the tools without a harness, run `npx -y @vscode-mcp/vscode-mcp-cli`. It exposes the same eight tools as subcommands, for example `vscode-cli get-diagnostics`, and its `--workspace` defaults to the current directory.

On Windows, the MCP tool `list_workspaces` cannot see named pipes and reports none. Use the helper to find the workspace path and pass it unchanged; [the skill](skills/vscode-mcp/SKILL.md) explains why.

## 4. Install superpowers

The steps depend on the harness: [Claude Code](.claude/INSTALL.md#superpowers) · [OpenCode](.opencode/INSTALL.md#superpowers)

## 5. Install the agents (OpenCode only)

See [OpenCode](.opencode/INSTALL.md#agents). This includes [choosing the models](.opencode/INSTALL.md#models) for `worker` and `explore`; `general` uses `worker`'s model.

Or skip this step and use the [Model Router plugin](.opencode/INSTALL.md#model-router-plugin) instead — pick one, not both.

## Finish

Restart the harness so it loads the changes.

Then delete the temporary clone, including `.git`:

```powershell
Remove-Item -Recurse -Force "$env:TEMP\agent-tools"
```

To update later, repeat steps 1, 2 and 5. External projects update as described in your harness file.
