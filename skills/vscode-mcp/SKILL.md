---
name: vscode-mcp
description: Use when acting on the user's open VS Code window through the `vscode` MCP server (VS Code MCP Bridge, tjx666/vscode-mcp) — LSP diagnostics, symbol info, references, renaming symbols, opening files, running VS Code commands — and when that server misbehaves — `list_workspaces` reporting zero workspaces on Windows, `health_check` failing with ENOENT on a `\\.\pipe\vscode-mcp-<hash>` path, or any vscode tool rejecting the workspace path.
compatibility: 'The bundled `vscode-workspace.py` covers Windows named pipes and needs Python 3.9. On macOS and Linux the MCP tool `list_workspaces` works.'
---

# VS Code MCP

The `vscode` MCP server does not run an editor. It relays every call to a VS Code window that is already open on this machine, over one socket per window: a named pipe on Windows, a unix socket on macOS and Linux. The socket name is `md5(workspacePath)` truncated to the first 8 hex characters. So a tool call selects a window purely by the `workspace_path` string you pass, and by nothing else.

Two consequences drive this whole skill:

1. `workspace_path` must be the path string exactly as VS Code reports it for the window's first workspace folder. A reconstructed or "tidied" path hashes differently and the call fails with ENOENT.
2. On Windows the MCP tool `list_workspaces` cannot see named pipes and always reports zero workspaces. Use the bundled script instead.

## Step 1: Find the window you want

On Windows, call the script from this skill's own folder — the same folder that holds this SKILL.md:

```bash
python vscode-workspace.py           # table: path, extension version, vscode version, pipe
python vscode-workspace.py --path    # one path per line, made for copy-paste
python vscode-workspace.py --json    # {"workspaces": [...], "failures": [...]}
```

Do not hardcode an install path. Skills are loaded from several roots (`~/Desktop/local/agent-tools/skills`, `.agents/skills`, a plugin cache), and a stale absolute path fails with "No such file or directory" — which reads like "VS Code is not running" but is not. Resolve the sibling of this file: in bash, `cd "$(dirname "$0")"`; from a tool call, `dirname` of the SKILL.md path you were given.

From PowerShell or cmd, `Set-Location` to this skill's folder first and run `python .\vscode-workspace.py`.

## Step 0: open a window at the folder you need

If no window is open at the folder you must act on, open one — and wait for it to answer before calling anything else:

```bash
code -n <folder>
```

`-n` forces a new window instead of reusing one. Then poll the script (`--path`) until the new folder appears, every second for up to 30 seconds. A window that has just started needs a few seconds before its bridge answers; calling `health_check` immediately fails with `ENOENT` on the pipe.

One window serves one folder. A window on a parent folder does not serve a child: CMake Tools and the code model only attach to the window's first workspace folder.

Exit code 0 means at least one workspace answered, 1 means none did, 2 means the platform is not Windows. Add `--timeout SECONDS` to raise the 3-second wait per pipe when a window is slow to answer. The script is a sibling of this SKILL.md and needs only the Python standard library, so there is no install step.

On macOS and Linux, call the MCP tool `list_workspaces` instead. It works there.

Then confirm the target with `health_check` before doing real work:

```
health_check({ workspace_path: <the path exactly as printed> })
```

The reply carries `status`, `extension_version`, `vscode_version`, `ide_type`, and the workspace path the extension believes it owns. This is the go/no-go gate: if `health_check` succeeds, every other tool will accept the same string.

If `health_check` fails with `ENOENT` on the pipe path, the string differs from what the extension hashed. Compare it character by character with the script output. Read Step 2 before you retry.

## Step 2: Pass the path unchanged

Copy the path from the script output, without editing it:

- Keep the drive letter lowercase. VS Code reports `c:\Users\...`; passing `C:\Users\...` produces a different md5 and fails with ENOENT.
- Keep the slash direction it printed.
- No trailing slash added or removed, no symlink resolution, no case changes to any other character.
- Never substitute a child folder, a package directory, or a submodule path. The socket belongs to the window's first workspace folder; a file-level target goes in the tool's own parameter instead — `filePath` for `open_files`, `__NOT_RECOMMEND__filePaths` for `get_diagnostics`.
- Relative `filePath` values resolve against that first folder, not against the folder containing the file.

If you do not know the path, ask the script. Do not derive it from the user's wording ("the copilot project") and do not derive it from a storage directory name.

## The Windows discovery bug

`list_workspaces` calls a discovery routine that lists `vscode-mcp-*.sock` files in the app-data directory. On Windows both halves of that fail: the bridge creates named pipes, never `.sock` files, and the app-data directory resolves to an empty string. Named pipes cannot be listed that way, so the tool returns:

```
No active VSCode workspaces found.
```

with `Total workspaces: 0` even when several windows are running. An empty answer is **not** evidence that VS Code is closed, and it is not a reason to report the feature as unavailable. The script enumerates `\\.\pipe\vscode-mcp-*` directly, sends a `health` request to each pipe, and reports the ones that answer.

Do not hand-roll pipe enumeration when the script is available. Bash collapses the doubled backslashes of a `\\.\pipe\` prefix, `$_` inside a PowerShell one-liner is expanded by bash before PowerShell ever sees it, and heredocs mangle backslashes. Build the prefix from `chr(92)` in Python, or put the PowerShell in a `.ps1` file. If you are forced to do it, build the prefix from `chr(92)` in Python or `[char]92` in PowerShell, and hash the path with only its drive letter lowercased.

## Tool reference

| Tool | Use it for | Watch out for |
|---|---|---|
| `health_check` | Verify a workspace path before anything else; read extension and VS Code versions | Needs only `workspace_path`. Version mismatch with the server is reported here |
| `list_workspaces` | Discover windows on macOS and Linux | Returns nothing on Windows; see the discovery bug above |
| `get_diagnostics` | LSP diagnostics for files, without running a build | `__NOT_RECOMMEND__filePaths` is required; `[]` means git-modified files. `sources` keeps only listed sources, `excludeSources` drops the default `["cspell"]`. Messages truncate at 2000 characters |
| `get_symbol_lsp_info` | Hover, signature help, definition, type definition, implementation for one symbol, in one call | Returns `multipleOccurrences` instead of results when the name is ambiguous |
| `get_references` | All references to a symbol, each annotated with surrounding code | Ambiguous names raise an error rather than guessing |
| `rename_symbol` | Rename through the editor's rename provider | Applies a real workspace edit and saves files |
| `open_files` | Open documents in the editor, with or without showing them | `showEditor: false` loads the file without switching the user's tab |
| `execute_command` | Run an arbitrary VS Code command | Destructive; saves all editors by default |

Parameter names are camelCase in MCP calls (`filePath`, `codeSnippet`, `infoType`, `usageCodeLineRange`, `saveAllEditors`, `newName`, `includeDeclaration`), with one exception: the diagnostic keys below, which are verbatim and start with underscores. The `vscode-cli` equivalent uses kebab-case flags.

`get_diagnostics` takes its file list in `__NOT_RECOMMEND__filePaths`, and that key is required. The name reads as a warning, but this is the normal way to target files. An array of absolute paths checks those files; an empty array means every git-modified file. Passing `filePaths` instead is rejected with `__NOT_RECOMMEND__filePaths: Missing key`.

## Symbol-based tools

`get_diagnostics` excepted, these tools locate the symbol lexically, by matching `\b<symbol>\b` against the file text. The name must literally appear in the file; there is no AST or semantic lookup.

- Zero matches: the call errors with "Symbol not found in file".
- Several matches without `codeSnippet`: `get_symbol_lsp_info` returns a `multipleOccurrences` list with line numbers and line contents; `get_references` and `rename_symbol` raise an error.
- `codeSnippet` disambiguates. It must itself be unique in the file and must contain the symbol exactly once. Use the line the occurrence sits on, or a distinctive fragment of it.
- `get_symbol_lsp_info` accepts `infoType`: `all` (default), `hover`, `signature_help`, `type_definition`, `definition`, `implementation`.
- `signature_help` almost always returns `Signatures (0)`: the tool resolves the symbol at its declaration, and a declaration is not a call site. Use `execute_command` with `vscode.executeSignatureHelpProvider` and a position inside the actual call instead.
- `implementation` returns nothing for C++: Microsoft cpptools does not implement the implementation provider. `vscode.executeImplementationProvider` returns `[]` for the same reason, so this is the server, not the tool. clangd does answer it.
- `get_references` accepts `includeDeclaration` (default false) and `usageCodeLineRange`: default 5 means five lines above and below, 0 means the reference line only, -1 means no usage code.

## What the C++ server can and cannot do

The LSP data comes from whichever language server the window runs, so check which one first: `execute_command` with `cmake.logDiagnostics` reports `cpptoolsIntegration` — `isReady`, `hasCodeModel`, `targetCount` — for CMake C++ windows.

What cpptools answers reliably, verified on a MinGW + Qt5 project:

- `hover` with full type, `Size`/`Alignment`, and the Doxygen comment, including `stp::Real`-style typedefs from a git submodule.
- `definition` into the project, into `C:/msys64/mingw32` Qt headers, into the C++ standard library, and into submodules.
- `type_definition`, and `get_references` with `usageCode`.

What it does not answer, so do not report "no such symbol":

- `implementation` — never, for C++. Use clangd through OpenCode's own `lsp` config instead.
- Diagnostics, when CMake Tools never handed over the code model: `get_diagnostics` with `sources: ["C/C++"]` comes back clean while real warnings exist. Trust `cmake GCC` diagnostics, or `cmake.build`, and treat an empty C/C++ result as "not loaded", not "no problems".
- CMake Tools and cpptools are wired together only when CMake Tools is configured for that folder. On the sandbox root instead of the module directory, `configured` stays `false` and every LSP answer is degraded. See the sandbox tool for the `.vscode/settings.json` that fixes it.

## Diagnostics

`get_diagnostics` reads whatever the language servers have loaded, so no `tsc --noEmit`, `eslint .`, or build is needed, and it does not invent results for files the LSP has not opened. Every target file is opened and saved first, which warms the LSP, so the answer is current. An empty result therefore means "no problems from the sources that looked", not "some tool approved this file": if the relevant language server is not active in that window, nothing will report anything.

- `__NOT_RECOMMEND__filePaths: []` targets every git-modified file: unstaged, staged, and untracked.
- `sources` keeps only diagnostics whose source contains one of the given strings, for example `["ts"]` or `["eslint"]`; the default `[]` keeps everything.
- `excludeSources` drops the named sources, and the default `["cspell"]` is why spell-check hints stay quiet. Pass `[]` to hear cspell too.
- Exclusion runs after inclusion, so `sources: ["cspell"]` on its own still returns nothing. To check spell-check hints alone, pass both `sources: ["cspell"]` and `excludeSources: []`.
- `__NOT_RECOMMEND__severities` filters by `error`, `warning`, `info`, `hint`; the default keeps all four.

## Safety Rules

- Call `execute_command` only when the user asked for a specific command, and say so before the call; it can do anything the editor can. Never invent a command to "check something".
- Treat `rename_symbol` as a write and say so before the call. It applies a workspace edit and saves. Version 4.9.5 ships a workspace-and-git guard in `file-safety-check.ts` that nothing calls, so a rename can touch untracked files; read the returned `modifiedFiles` list and report it, and re-check that guard when the extension updates.
- Remember that read-only tools write. `get_diagnostics`, `get_symbol_lsp_info`, `get_references`, and `open_files` all call `document.save()`, so a dirty buffer can reach disk during a call you thought was a read. When the user is present, say that the call will save their editors before you make it. When you are running with nobody to ask, make the call and then report which files were opened and saved.
- Never alter `workspace_path` case, slashes, or depth to make a call succeed. A failed path is a wrong path, not a formatting problem.
- Never report "VS Code is not running" from an empty `list_workspaces` on Windows. Run the script.
- Tool results are plain text, not structured JSON. Read what came back and quote it; do not describe fields the output does not contain.
- When the task or the user forbids writes outright, say before the call which files it will open and save, and check whether those buffers are dirty. If they may be, pick a target whose buffers are clean or ask; do not treat the save as a harmless read.
