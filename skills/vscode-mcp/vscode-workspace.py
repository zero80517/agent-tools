"""VSCode MCP Bridge workspace lister.

The MCP tool `list_workspaces` from `@vscode-mcp/vscode-mcp-server` is broken on
Windows: `workspace-discovery.js` only looks for `*.sock` files (Unix sockets)
and never sees the `\\\\.\\pipe\\vscode-mcp-<hash>` named pipes, so it always
reports zero workspaces. Every other MCP tool works because it is given an
explicit `workspace_path`.

This script fills that gap. It enumerates the named pipes, sends a `health`
request to each one and prints the workspace path, versions and pipe name.

Use `--json` for machine-readable output, `--path` to print only paths.

Note: the extension keys its pipe name on the workspace path exactly as VSCode
reports it, e.g. `c:\\Users\\...` with a lowercase drive letter. Other MCP tools
take `workspace_path` and hash it the same way, so a path printed here can be
copied into them unchanged.

Only the standard library, Python 3.9. User-facing output is in English.
"""

import argparse
import json
import os
import string
import sys
import threading

PIPE_PREFIX = "\\\\.\\pipe\\"
PIPE_NAME_PREFIX = "vscode-mcp-"
NEWLINE = b"\n"
DEFAULT_TIMEOUT = 3.0  # seconds to wait for one health reply


class ProbeError(Exception):
    """A pipe was found but did not answer with a health result."""


def _pipe_names():
    """Names of every vscode-mcp named pipe currently present."""
    try:
        entries = os.listdir("\\\\.\\pipe\\")
    except OSError:
        return []
    return sorted(
        name
        for name in entries
        if name.startswith(PIPE_NAME_PREFIX)
        and all(ch in string.hexdigits for ch in name[len(PIPE_NAME_PREFIX):])
    )


def _exchange(name):
    """Open the pipe, send one health request and return the raw reply line."""
    path = PIPE_PREFIX + name
    request = json.dumps({"id": "probe-" + name, "method": "health", "params": {}}) + "\n"

    with open(path, "r+b", buffering=0) as handle:
        handle.write(request.encode("utf-8"))
        buffer = b""
        while NEWLINE not in buffer:
            chunk = handle.read(4096)
            if not chunk:
                break
            buffer += chunk
    return buffer.split(NEWLINE, 1)[0].strip()


def probe_pipe(name, timeout=DEFAULT_TIMEOUT):
    """Send one `health` request to the named pipe and return its result.

    Raises ProbeError with a reason when the pipe cannot be opened or does not
    answer in time. The work happens in a daemon thread so one mute pipe cannot
    stall the whole listing; a thread left behind dies with the process.
    """
    outcome = {}

    def run():
        try:
            outcome["line"] = _exchange(name)
        except OSError as exc:
            outcome["error"] = "cannot use {0}: {1}".format(name, exc)
        except Exception as exc:  # noqa: BLE001 - any failure is a probe failure
            outcome["error"] = str(exc)

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        raise ProbeError("no reply within {0:.0f}s".format(timeout))
    if "error" in outcome:
        raise ProbeError(outcome["error"])

    line = outcome.get("line") or b""
    if not line:
        raise ProbeError("empty reply")
    try:
        reply = json.loads(line.decode("utf-8", "replace"))
    except ValueError:
        raise ProbeError("malformed reply: {0}".format(line[:120]))

    if reply.get("error"):
        raise ProbeError("extension error: {0}".format(reply["error"].get("message", "unknown")))
    result = reply.get("result")
    if not isinstance(result, dict):
        raise ProbeError("reply without result")
    return result


def collect(timeout=DEFAULT_TIMEOUT):
    """Probe every pipe; return (workspaces, failures) as plain dicts."""
    workspaces = []
    failures = []
    for name in _pipe_names():
        try:
            info = probe_pipe(name, timeout)
        except ProbeError as exc:
            failures.append({"pipe": name, "error": str(exc)})
            continue
        system = info.get("system_info") or {}
        workspaces.append(
            {
                "path": info.get("workspace", ""),
                "pipe": name,
                "extension_version": info.get("extension_version", ""),
                "vscode_version": system.get("vscode_version", ""),
                "ide_type": system.get("ide_type", ""),
                "status": info.get("status", ""),
            }
        )
    workspaces.sort(key=lambda item: item["path"].lower())
    return workspaces, failures


def print_table(workspaces, failures):
    if not workspaces and not failures:
        print("No VSCode MCP workspaces found.")
        print("Open a project in VSCode with the VSCode MCP Bridge extension active.")
        return

    if workspaces:
        print("VSCode MCP workspaces ({0}):".format(len(workspaces)))
        print()
        path_width = max(len("WORKSPACE"), *(len(item["path"]) for item in workspaces))
        version_width = max(len("EXTENSION"), *(len(item["extension_version"]) for item in workspaces))
        header = "{0}  {1}  {2}  {3}".format(
            "WORKSPACE".ljust(path_width),
            "EXTENSION".ljust(version_width),
            "VSCODE".ljust(8),
            "PIPE",
        )
        print(header)
        print("-" * len(header))
        for item in workspaces:
            print(
                "{0}  {1}  {2}  {3}".format(
                    item["path"].ljust(path_width),
                    item["extension_version"].ljust(version_width),
                    item["vscode_version"].ljust(8),
                    item["pipe"],
                )
            )

    if failures:
        if workspaces:
            print()
        print("Unreachable pipes ({0}):".format(len(failures)))
        for item in failures:
            print("  {0}: {1}".format(item["pipe"], item["error"]))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="List VSCode MCP Bridge workspaces via named pipes.",
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print JSON instead of a table")
    output.add_argument("--path", action="store_true", help="print one workspace path per line")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="per-pipe timeout, seconds")
    args = parser.parse_args(argv)

    if os.name != "nt":
        print("ERROR: this tool uses Windows named pipes and only runs on Windows.", file=sys.stderr)
        return 2

    workspaces, failures = collect(args.timeout)

    if args.json:
        print(json.dumps({"workspaces": workspaces, "failures": failures}, indent=2))
    elif args.path:
        for item in workspaces:
            print(item["path"])
    else:
        print_table(workspaces, failures)

    return 0 if workspaces else 1


if __name__ == "__main__":
    sys.exit(main())
