#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tests for the stdlib CDP/WebSocket fetch path in arena_import.py.

Stdlib unittest only (no pytest). No default test opens a network socket or
launches a browser: the CDP tests drive an in-memory fake socket, and the live
check is opt-in through ARENA_E2E=1.

    python -m unittest discover -s tests/provider-monitor -v
"""

import contextlib
import json
import os
import socket
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "skills" / "provider-monitor" / "scripts"))

import arena_import as ai  # noqa: E402


def server_frame(payload, opcode=0x1, fin=True):
    """Build an unmasked server->client RFC 6455 frame (independent helper)."""
    if not isinstance(payload, bytes):
        payload = payload.encode("utf-8")
    header = bytearray([(0x80 if fin else 0x00) | (opcode & 0x0F)])
    length = len(payload)
    if length < 126:
        header.append(length)
    elif length < 65536:
        header.append(126)
        header.extend(struct.pack("!H", length))
    else:
        header.append(127)
        header.extend(struct.pack("!Q", length))
    return bytes(header) + payload


def unmask_client_frame(frame):
    """Decode a masked client->server frame into (fin, opcode, payload)."""
    frame = bytes(frame)
    b0, b1 = frame[0], frame[1]
    fin = bool(b0 & 0x80)
    opcode = b0 & 0x0F
    masked = bool(b1 & 0x80)
    length = b1 & 0x7F
    pos = 2
    if length == 126:
        length = struct.unpack("!H", frame[pos:pos + 2])[0]
        pos += 2
    elif length == 127:
        length = struct.unpack("!Q", frame[pos:pos + 8])[0]
        pos += 8
    if not masked:
        raise AssertionError("client frames must be masked")
    mask = frame[pos:pos + 4]
    pos += 4
    masked_payload = frame[pos:pos + length]
    payload = bytes(b ^ mask[i % 4] for i, b in enumerate(masked_payload))
    return fin, opcode, payload


def result_frame(req, result):
    return server_frame(json.dumps({"id": req["id"], "result": result}).encode("utf-8"))


class FakeSocket:
    """In-memory websocket socket: decodes client frames, feeds canned replies."""

    def __init__(self, chunks=None, responder=None, max_recv=None):
        self._buf = bytearray()
        self._chunks = list(chunks or [])
        self.responder = responder
        self.max_recv = max_recv
        self.sent = []
        self.timeouts = []
        self.closed = False
        self.calls = []

    def sendall(self, data):
        raw = bytes(data)
        self.sent.append(raw)
        _fin, opcode, payload = unmask_client_frame(raw)
        if opcode == 0x1 and self.responder is not None:
            message = json.loads(payload.decode("utf-8"))
            self.calls.append(message)
            reply = self.responder(message)
            if reply:
                self._buf.extend(reply)

    def recv(self, n):
        if self._buf:
            size = n if self.max_recv is None else min(n, self.max_recv)
            data = bytes(self._buf[:size])
            del self._buf[:size]
            return data
        if self._chunks:
            chunk = self._chunks.pop(0)
            if isinstance(chunk, BaseException):
                raise chunk
            return chunk
        return b""

    def settimeout(self, value):
        self.timeouts.append(value)

    def close(self):
        self.closed = True


class FakeProc:
    def __init__(self):
        self.terminated = 0
        self.killed = 0
        self.wait_calls = []
        self.exit_code = None

    def poll(self):
        return self.exit_code

    def terminate(self):
        self.terminated += 1

    def wait(self, timeout=None):
        self.wait_calls.append(timeout)
        return 0

    def kill(self):
        self.killed += 1


class FrameCodecTests(unittest.TestCase):
    def test_encode_frame_is_masked_client_text_frame(self):
        payload = b'{"id":1,"method":"Runtime.evaluate"}'
        frame = ai._encode_frame(payload)
        self.assertEqual(frame[0], 0x81)
        self.assertTrue(frame[1] & 0x80)
        self.assertEqual(frame[1] & 0x7F, len(payload))
        self.assertEqual(len(frame), 2 + 4 + len(payload))
        mask = frame[2:6]
        unmasked = bytes(b ^ mask[i % 4] for i, b in enumerate(frame[6:]))
        self.assertEqual(unmasked, payload)

    def test_encode_frame_uses_7bit_boundary_and_opcode(self):
        self.assertEqual(ai._encode_frame(b"x" * 125)[1] & 0x7F, 125)
        for opcode, first_byte in ((0x8, 0x88), (0x9, 0x89), (0xA, 0x8A)):
            self.assertEqual(ai._encode_frame(b"", opcode=opcode)[0], first_byte)

    def test_encode_frame_16bit_length(self):
        payload = b"y" * 200
        frame = ai._encode_frame(payload)
        self.assertEqual(frame[1] & 0x7F, 126)
        self.assertEqual(struct.unpack("!H", frame[2:4])[0], 200)
        self.assertEqual(len(frame), 4 + 4 + 200)

    def test_encode_frame_64bit_length(self):
        payload = b"z" * 70000
        frame = ai._encode_frame(payload)
        self.assertEqual(frame[1] & 0x7F, 127)
        self.assertEqual(struct.unpack("!Q", frame[2:10])[0], 70000)
        self.assertEqual(len(frame), 10 + 4 + 70000)

    def test_parse_frames_unmasked_small_frame(self):
        buf = bytearray(server_frame(b"hello"))
        frames = ai._parse_frames(buf)
        self.assertEqual(len(frames), 1)
        frame = frames[0]
        self.assertEqual((frame.opcode, frame.payload, frame.fin), (0x1, b"hello", True))
        self.assertEqual(len(buf), 0)

    def test_parse_frames_handles_16_and_64_bit_lengths(self):
        payloads = [b"a" * 300, b"b" * 70000]
        buf = bytearray(b"".join(server_frame(p) for p in payloads))
        frames = ai._parse_frames(buf)
        self.assertEqual([f.payload for f in frames], payloads)
        self.assertEqual(len(buf), 0)

    def test_parse_frames_keeps_incomplete_frames_in_buffer(self):
        frame = server_frame(b"partial payload")
        buf = bytearray(frame[:5])
        self.assertEqual(ai._parse_frames(buf), [])
        self.assertEqual(bytes(buf), frame[:5])
        buf.extend(frame[5:])
        frames = ai._parse_frames(buf)
        self.assertEqual(len(frames), 1)
        self.assertEqual(frames[0].payload, b"partial payload")
        self.assertEqual(len(buf), 0)

    def test_parse_frames_keeps_incomplete_extended_length_header(self):
        frame = server_frame(b"q" * 200)
        buf = bytearray(frame[:3])  # 2 header bytes + 1 of the 2 length bytes
        self.assertEqual(ai._parse_frames(buf), [])
        self.assertEqual(len(buf), 3)

    def test_parse_frames_multiple_frames_and_fragmentation_flags(self):
        raw = server_frame(b"one", opcode=0x1)
        raw += server_frame(b"two", opcode=0x9, fin=True)
        raw += server_frame(b"frag-", opcode=0x1, fin=False)
        raw += server_frame(b"ment", opcode=0x0, fin=True)
        frames = ai._parse_frames(bytearray(raw))
        self.assertEqual(
            [(f.opcode, f.fin, f.payload) for f in frames],
            [
                (0x1, True, b"one"),
                (0x9, True, b"two"),
                (0x1, False, b"frag-"),
                (0x0, True, b"ment"),
            ],
        )

    def test_parse_frames_empty_control_payload(self):
        frames = ai._parse_frames(bytearray(server_frame(b"", opcode=0xA)))
        self.assertEqual((frames[0].opcode, frames[0].payload, frames[0].fin), (0xA, b"", True))

    def test_parse_frames_rejects_masked_server_frame(self):
        payload = b"nope"
        mask = b"\x01\x02\x03\x04"
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        frame = bytes([0x81, 0x80 | len(payload)]) + mask + masked
        with self.assertRaises(ai._WSProtocolError):
            ai._parse_frames(bytearray(frame))


class CDPTests(unittest.TestCase):
    def test_call_matches_id_and_skips_events(self):
        requests = []

        def responder(req):
            requests.append(req)
            event = server_frame(
                json.dumps({"method": "Page.loadEventFired", "params": {"ts": 1}}).encode()
            )
            reply = server_frame(json.dumps({"id": req["id"], "result": {"value": 42}}).encode())
            return event + reply

        sock = FakeSocket(responder=responder)
        cdp = ai._CDP(sock)
        result = cdp.call(
            "Runtime.evaluate",
            {"expression": "1 + 1"},
            session_id="S1",
            timeout=5.0,
        )
        self.assertEqual(result, {"value": 42})
        self.assertEqual(len(requests), 1)
        req = requests[0]
        self.assertEqual(req["method"], "Runtime.evaluate")
        self.assertEqual(req["params"], {"expression": "1 + 1"})
        self.assertEqual(req["sessionId"], "S1")
        self.assertIsInstance(req["id"], int)
        fin, opcode, payload = unmask_client_frame(sock.sent[0])
        self.assertTrue(fin)
        self.assertEqual(opcode, 0x1)
        self.assertEqual(json.loads(payload.decode("utf-8")), req)

    def test_call_omits_absent_params_and_session(self):
        requests = []

        def responder(req):
            requests.append(req)
            return result_frame(req, {"targetId": "T1"})

        sock = FakeSocket(responder=responder)
        cdp = ai._CDP(sock)
        result = cdp.call("Target.createTarget")
        self.assertEqual(result, {"targetId": "T1"})
        self.assertNotIn("params", requests[0])
        self.assertNotIn("sessionId", requests[0])

    def test_call_raises_arena_import_error_on_cdp_error(self):
        def responder(req):
            return server_frame(
                json.dumps(
                    {
                        "id": req["id"],
                        "error": {"code": -32000, "message": "Cannot find context with specified id"},
                    }
                ).encode()
            )

        sock = FakeSocket(responder=responder)
        cdp = ai._CDP(sock)
        with self.assertRaises(ai.ArenaImportError) as ctx:
            cdp.call("Runtime.evaluate", {"expression": "document.title"}, timeout=5.0)
        self.assertEqual(ctx.exception.code, "LAUNCH_FAILED")
        self.assertIn("Cannot find context with specified id", str(ctx.exception))

    def test_call_reassembles_fragmented_response_with_interleaved_ping(self):
        message = json.dumps({"id": 1, "result": {"value": "fragmented ok"}}).encode()
        # id is replaced at responder time below
        def responder(req):
            body = json.dumps({"id": req["id"], "result": {"value": "fragmented ok"}}).encode()
            cut1 = len(body) // 3
            cut2 = 2 * len(body) // 3
            ping = server_frame(b"beat", opcode=0x9)
            return (
                server_frame(body[:cut1], opcode=0x1, fin=False)
                + ping
                + server_frame(body[cut1:cut2], opcode=0x0, fin=False)
                + server_frame(body[cut2:], opcode=0x0, fin=True)
            )

        sock = FakeSocket(responder=responder)
        cdp = ai._CDP(sock)
        self.assertEqual(cdp.call("Runtime.evaluate"), {"value": "fragmented ok"})
        self.assertEqual(len(sock.sent), 2)
        fin, opcode, payload = unmask_client_frame(sock.sent[1])
        self.assertTrue(fin)
        self.assertEqual(opcode, 0xA)
        self.assertEqual(payload, b"beat")

    def test_call_answers_ping_with_pong(self):
        def responder(req):
            return server_frame(b"ping-body", opcode=0x9) + result_frame(req, {"ok": True})

        sock = FakeSocket(responder=responder)
        cdp = ai._CDP(sock)
        self.assertEqual(cdp.call("Runtime.evaluate"), {"ok": True})
        self.assertEqual(len(sock.sent), 2)
        fin, opcode, payload = unmask_client_frame(sock.sent[1])
        self.assertTrue(fin)
        self.assertEqual(opcode, 0xA)
        self.assertEqual(payload, b"ping-body")

    def test_call_raises_on_close_frame(self):
        def responder(req):
            return server_frame(b"", opcode=0x8)

        sock = FakeSocket(responder=responder)
        cdp = ai._CDP(sock)
        with self.assertRaises(ai.ArenaImportError) as ctx:
            cdp.call("Runtime.evaluate", timeout=5.0)
        self.assertEqual(ctx.exception.code, "LAUNCH_FAILED")
        self.assertIn("closed", str(ctx.exception).lower())

    def test_call_raises_browser_timeout_on_socket_timeout(self):
        sock = FakeSocket(chunks=[socket.timeout("timed out")])
        cdp = ai._CDP(sock)
        with self.assertRaises(ai.ArenaImportError) as ctx:
            cdp.call("Runtime.evaluate", timeout=1.0)
        self.assertEqual(ctx.exception.code, "BROWSER_TIMEOUT")

    def test_call_raises_on_connection_eof(self):
        sock = FakeSocket()
        cdp = ai._CDP(sock)
        with self.assertRaises(ai.ArenaImportError) as ctx:
            cdp.call("Runtime.evaluate", timeout=1.0)
        self.assertEqual(ctx.exception.code, "LAUNCH_FAILED")
        self.assertIn("closed", str(ctx.exception).lower())

    def test_call_handles_64bit_response_across_chunked_reads(self):
        big = "x" * 70000

        def responder(req):
            return result_frame(req, {"value": big})

        sock = FakeSocket(responder=responder, max_recv=4096)
        cdp = ai._CDP(sock)
        result = cdp.call("Runtime.evaluate", timeout=5.0)
        self.assertEqual(result, {"value": big})

    def test_call_handles_partial_reads_of_multiple_frames(self):
        def responder(req):
            event = server_frame(json.dumps({"method": "Page.frameNavigated"}).encode())
            return event + result_frame(req, {"value": "chunked"})

        sock = FakeSocket(responder=responder, max_recv=3)
        cdp = ai._CDP(sock)
        self.assertEqual(cdp.call("Runtime.evaluate", timeout=5.0), {"value": "chunked"})


class FindBrowserTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def fake_exe(self, name):
        path = self.dir / name
        path.write_bytes(b"")
        return path

    def test_env_override_wins(self):
        exe = self.fake_exe("custom-browser.exe")
        with mock.patch.dict(os.environ, {"ARENA_BROWSER": str(exe)}, clear=False):
            with mock.patch.object(
                ai, "_WINDOWS_BROWSER_PATHS", [str(self.fake_exe("msedge.exe"))]
            ):
                with mock.patch.object(ai.shutil, "which", return_value=None):
                    self.assertEqual(ai.find_browser().resolve(), exe.resolve())

    def test_env_override_missing_file_raises_browser_not_found(self):
        missing = self.dir / "no-such-browser.exe"
        with mock.patch.dict(os.environ, {"ARENA_BROWSER": str(missing)}, clear=False):
            with self.assertRaises(ai.ArenaImportError) as ctx:
                ai.find_browser()
        self.assertEqual(ctx.exception.code, "BROWSER_NOT_FOUND")

    def test_known_paths_checked_in_order(self):
        first = self.dir / "first.exe"
        second = self.fake_exe("second.exe")
        third = self.fake_exe("third.exe")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ARENA_BROWSER", None)
            with mock.patch.object(
                ai, "_WINDOWS_BROWSER_PATHS", [str(first), str(second), str(third)]
            ):
                with mock.patch.object(
                    ai.shutil, "which", side_effect=AssertionError("which must not run")
                ):
                    found = ai.find_browser()
        self.assertEqual(found.resolve(), second.resolve())

    def test_which_fallback_order_excludes_firefox(self):
        exe = self.fake_exe("chrome.exe")
        calls = []

        def fake_which(name):
            calls.append(name)
            return str(exe) if name == "chrome" else None

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ARENA_BROWSER", None)
            with mock.patch.object(
                ai, "_WINDOWS_BROWSER_PATHS", [str(self.dir / "absent.exe")]
            ):
                with mock.patch.object(ai.shutil, "which", side_effect=fake_which):
                    found = ai.find_browser()
        self.assertEqual(found.resolve(), exe.resolve())
        self.assertEqual(calls, ["msedge", "google-chrome", "chrome"])
        self.assertNotIn("firefox", calls)

    def test_nothing_found_raises_browser_not_found(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ARENA_BROWSER", None)
            with mock.patch.object(
                ai, "_WINDOWS_BROWSER_PATHS", [str(self.dir / "absent.exe")]
            ):
                with mock.patch.object(ai.shutil, "which", return_value=None):
                    with self.assertRaises(ai.ArenaImportError) as ctx:
                        ai.find_browser()
        self.assertEqual(ctx.exception.code, "BROWSER_NOT_FOUND")


DEFAULT_BOARD_HTML = (
    "<html><head><title>Agent Arena Leaderboard</title></head>"
    "<body><script>self.__next_f.push([1,\"avgScore contenderName\"])</script>"
    "ok</body></html>"
)


class FetchBoardTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.popen_calls = []
        self.profiles = []
        self.proc = FakeProc()
        self.sock = None
        self.ws_connect_mock = None

    @contextlib.contextmanager
    def browser(self, responder, ws_url="ws://127.0.0.1:9222/devtools/browser/abc"):
        sock = FakeSocket(responder=responder)
        self.sock = sock

        def fake_popen(cmd, **kwargs):
            self.popen_calls.append(list(cmd))
            for arg in cmd:
                if str(arg).startswith("--user-data-dir="):
                    self.profiles.append(Path(str(arg).split("=", 1)[1]))
            return self.proc

        with mock.patch.object(ai, "find_browser", return_value=Path(r"C:\fake\msedge.exe")):
            with mock.patch.object(ai.subprocess, "Popen", side_effect=fake_popen):
                with mock.patch.object(ai, "_devtools_ws_url", return_value=ws_url):
                    with mock.patch.object(ai, "_ws_connect", return_value=sock) as connect:
                        self.ws_connect_mock = connect
                        yield sock

    def make_responder(self, html=None, titles=None, snapshots=None):
        snapshots = list(snapshots or [])
        if html is None:
            html = snapshots[-1] if snapshots else DEFAULT_BOARD_HTML
        titles = list(titles or ["Agent Arena Leaderboard: AI Agent Rankings & Benchmarks"])
        state = {"title_calls": 0, "expressions": []}

        def current_html(index):
            if snapshots:
                return snapshots[min(index, len(snapshots) - 1)]
            return html

        def responder(req):
            method = req.get("method")
            params = req.get("params") or {}
            if method == "Target.createTarget":
                return result_frame(req, {"targetId": "T1"})
            if method == "Target.attachToTarget":
                return result_frame(req, {"sessionId": "S1"})
            if method == "Target.closeTarget":
                return result_frame(req, {"success": True})
            if method == "Runtime.evaluate":
                expression = params.get("expression", "")
                state["expressions"].append(expression)
                if expression == "document.documentElement.outerHTML":
                    page = current_html(max(state["title_calls"] - 1, 0))
                    return result_frame(req, {"result": {"type": "string", "value": page}})
                index = min(state["title_calls"], len(titles) - 1)
                poll_html = current_html(state["title_calls"])
                payload_ready = (
                    "avgScore" in poll_html and "contenderName" in poll_html
                )
                state["title_calls"] += 1
                value = json.dumps(
                    {
                        "t": titles[index],
                        "r": "complete",
                        "p": payload_ready,
                    }
                )
                return result_frame(req, {"result": {"type": "string", "value": value}})
            return result_frame(req, {})

        return responder, state

    def test_fetch_sequence_returns_outer_html_and_cleans_up(self):
        html = (
            "<html><head><title>Agent Arena Leaderboard</title></head>"
            "<body>avgScore contenderName ok</body></html>"
        )
        responder, _state = self.make_responder(html=html)
        with self.browser(responder):
            result = ai.fetch_board_html(timeout=5.0)
        self.assertEqual(result, html)

        cmd = self.popen_calls[0]
        self.assertEqual(cmd[0], r"C:\fake\msedge.exe")
        self.assertTrue(cmd[1].startswith("--remote-debugging-port="))
        self.assertTrue(cmd[1].split("=", 1)[1].isdigit())
        self.assertTrue(cmd[2].startswith("--user-data-dir="))
        self.assertEqual(
            cmd[3:],
            ["--no-first-run", "--no-default-browser-check", "--new-window", "about:blank"],
        )
        self.assertFalse(any("--headless" in part for part in cmd))
        self.assertFalse(any("--remote-allow-origins" in part for part in cmd))

        messages = self.sock.calls
        self.assertEqual(
            [req["method"] for req in messages],
            [
                "Target.createTarget",
                "Target.attachToTarget",
                "Runtime.evaluate",
                "Runtime.evaluate",
                "Target.closeTarget",
            ],
        )
        self.assertEqual(messages[0]["params"], {"url": ai.BOARD_URL})
        self.assertEqual(
            messages[1]["params"], {"targetId": "T1", "flatten": True}
        )
        title_eval = messages[2]
        self.assertEqual(title_eval["sessionId"], "S1")
        self.assertTrue(title_eval["params"]["returnByValue"])
        outer_eval = messages[3]
        self.assertEqual(outer_eval["sessionId"], "S1")
        self.assertEqual(outer_eval["params"]["expression"], "document.documentElement.outerHTML")
        self.assertTrue(outer_eval["params"]["returnByValue"])
        self.assertEqual(messages[4]["params"], {"targetId": "T1"})

        self.assertEqual(len(self.profiles), 1)
        self.assertFalse(self.profiles[0].exists())
        self.assertEqual(self.proc.terminated, 1)
        self.assertTrue(self.sock.closed)
        fin, opcode, _payload = unmask_client_frame(self.sock.sent[-1])
        self.assertTrue(fin)
        self.assertEqual(opcode, 0x8)

    def test_fetch_uses_custom_url(self):
        responder, _state = self.make_responder()
        with self.browser(responder):
            ai.fetch_board_html(url="https://example.test/board", timeout=5.0)
        self.assertEqual(
            self.sock.calls[0]["params"], {"url": "https://example.test/board"}
        )

    def test_fetch_uses_explicit_browser_without_discovery(self):
        responder, _state = self.make_responder()
        with self.browser(responder):
            with mock.patch.object(
                ai, "find_browser", side_effect=AssertionError("must not be called")
            ):
                ai.fetch_board_html(browser=Path(r"C:\custom\brave.exe"), timeout=5.0)
        self.assertEqual(self.popen_calls[0][0], r"C:\custom\brave.exe")

    def test_fetch_polls_while_challenge_title_then_succeeds(self):
        html = "<html><body>avgScore contenderName board</body></html>"
        responder, state = self.make_responder(
            html=html,
            titles=["Just a moment...", "Just a moment...", "Agent Arena Leaderboard"],
        )
        with self.browser(responder):
            with mock.patch.object(ai, "BOARD_POLL_INTERVAL", 0.0):
                result = ai.fetch_board_html(timeout=5.0)
        self.assertEqual(result, html)
        self.assertEqual(state["title_calls"], 3)
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())

    def test_fetch_title_without_payload_markers_times_out(self):
        html = "<html><head><title>Agent Arena Leaderboard</title></head><body>loading</body></html>"
        responder, state = self.make_responder(html=html)
        with self.browser(responder):
            with mock.patch.object(ai, "BOARD_POLL_INTERVAL", 0.01):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.fetch_board_html(timeout=0.15)
        self.assertEqual(ctx.exception.code, "BROWSER_TIMEOUT")
        self.assertGreaterEqual(state["title_calls"], 1)
        self.assertNotIn("document.documentElement.outerHTML", state["expressions"])
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())
        self.assertTrue(self.sock.closed)

    def test_fetch_waits_for_payload_markers_after_board_title(self):
        early_html = (
            "<html><head><title>Agent Arena Leaderboard</title></head>"
            "<body>loading</body></html>"
        )
        late_html = (
            "<html><head><title>Agent Arena Leaderboard</title></head>"
            "<body><script>self.__next_f.push([1,\"avgScore contenderName\"])"
            "</script>ready</body></html>"
        )
        responder, state = self.make_responder(snapshots=[early_html, late_html])
        with self.browser(responder):
            with mock.patch.object(ai, "BOARD_POLL_INTERVAL", 0.0):
                result = ai.fetch_board_html(timeout=5.0)
        self.assertEqual(result, late_html)
        self.assertEqual(state["title_calls"], 2)
        self.assertEqual(
            state["expressions"][-1], "document.documentElement.outerHTML"
        )
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())

    def test_fetch_cloudflare_challenge_timeout_raises(self):
        responder, state = self.make_responder(titles=["Just a moment..."])
        with self.browser(responder):
            with mock.patch.object(ai, "BOARD_POLL_INTERVAL", 0.01):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.fetch_board_html(timeout=0.15)
        self.assertEqual(ctx.exception.code, "CLOUDFLARE_BLOCKED")
        self.assertTrue(ctx.exception.hint)
        self.assertGreaterEqual(state["title_calls"], 1)
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())
        self.assertTrue(self.sock.closed)

    def test_fetch_non_challenge_timeout_raises_browser_timeout(self):
        responder, _state = self.make_responder(titles=["Loading..."])
        with self.browser(responder):
            with mock.patch.object(ai, "BOARD_POLL_INTERVAL", 0.01):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.fetch_board_html(timeout=0.15)
        self.assertEqual(ctx.exception.code, "BROWSER_TIMEOUT")
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())

    def test_fetch_too_large_raises_and_cleans_up(self):
        responder, _state = self.make_responder(
            html="<html>avgScore contenderName" + "x" * 100 + "</html>"
        )
        with self.browser(responder):
            with mock.patch.object(ai, "MAX_HTML_BYTES", 64):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.fetch_board_html(timeout=5.0)
        self.assertEqual(ctx.exception.code, "FETCH_TOO_LARGE")
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())
        self.assertTrue(self.sock.closed)

    def test_fetch_dumps_html_when_arena_keep_html_is_set(self):
        keep = self.dir / "kept.html"
        responder, _state = self.make_responder(html="<html>avgScore contenderName kept</html>")
        with self.browser(responder):
            with mock.patch.dict(os.environ, {"ARENA_KEEP_HTML": str(keep)}, clear=False):
                result = ai.fetch_board_html(timeout=5.0)
        self.assertEqual(keep.read_text(encoding="utf-8"), result)

    def test_fetch_rejects_non_local_devtools_host(self):
        responder, _state = self.make_responder()
        with self.browser(responder, ws_url="ws://evil.example:9222/devtools/browser/x"):
            with self.assertRaises(ai.ArenaImportError) as ctx:
                ai.fetch_board_html(timeout=0.2)
        self.assertEqual(ctx.exception.code, "LAUNCH_FAILED")
        self.ws_connect_mock.assert_not_called()
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())

    def test_fetch_maps_popen_oserror_to_launch_failed(self):
        def boom(cmd, **kwargs):
            self.popen_calls.append(list(cmd))
            for arg in cmd:
                if str(arg).startswith("--user-data-dir="):
                    self.profiles.append(Path(str(arg).split("=", 1)[1]))
            raise OSError("cannot execute")

        with mock.patch.object(ai, "find_browser", return_value=Path(r"C:\fake\msedge.exe")):
            with mock.patch.object(ai.subprocess, "Popen", side_effect=boom):
                with self.assertRaises(ai.ArenaImportError) as ctx:
                    ai.fetch_board_html(timeout=0.2)
        self.assertEqual(ctx.exception.code, "LAUNCH_FAILED")
        self.assertEqual(len(self.profiles), 1)
        self.assertFalse(self.profiles[0].exists())

    def test_fetch_devtools_timeout_raises_browser_timeout(self):
        def fake_popen(cmd, **kwargs):
            self.popen_calls.append(list(cmd))
            for arg in cmd:
                if str(arg).startswith("--user-data-dir="):
                    self.profiles.append(Path(str(arg).split("=", 1)[1]))
            return self.proc

        with mock.patch.object(ai, "find_browser", return_value=Path(r"C:\fake\msedge.exe")):
            with mock.patch.object(ai.subprocess, "Popen", side_effect=fake_popen):
                with mock.patch.object(ai, "_devtools_ws_url", return_value=""):
                    with self.assertRaises(ai.ArenaImportError) as ctx:
                        ai.fetch_board_html(timeout=0.1)
        self.assertEqual(ctx.exception.code, "BROWSER_TIMEOUT")
        self.assertEqual(self.proc.terminated, 1)
        self.assertEqual(len(self.profiles), 1)
        self.assertFalse(self.profiles[0].exists())

    def test_fetch_cleanup_runs_on_keyboard_interrupt(self):
        def responder(req):
            raise KeyboardInterrupt()

        with self.browser(responder):
            with self.assertRaises(KeyboardInterrupt):
                ai.fetch_board_html(timeout=1.0)
        self.assertEqual(self.proc.terminated, 1)
        self.assertFalse(self.profiles[0].exists())
        self.assertTrue(self.sock.closed)


@unittest.skipUnless(
    os.environ.get("ARENA_E2E"),
    "set ARENA_E2E=1 to fetch the live Arena board with a visible browser",
)
class LiveFetchTests(unittest.TestCase):
    def test_fetch_live_board_and_parse(self):
        html = ai.fetch_board_html()
        self.assertIn("Agent Arena Leaderboard", html[:200000])
        rows = ai.build_rows(html)
        self.assertGreater(len(rows), 10)
        self.assertTrue(rows[0]["snapshot_date"])


if __name__ == "__main__":
    unittest.main()
