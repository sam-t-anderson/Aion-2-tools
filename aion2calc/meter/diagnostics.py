"""Opt-in TCP diagnostics, streamed to disk without a session record limit."""
from __future__ import annotations

from collections import deque
import json
import os
import threading
import time
import uuid
import zipfile


class Recorder:
    def __init__(self, max_bytes: int | None = None, max_records: int | None = None):
        self.rows = deque()
        self.bytes = 0
        self.max_bytes = max_bytes
        self.max_records = max_records
        self.discarded = 0
        self.lock = threading.Lock()
        self.count = 0
        self.spool_bytes = 0
        self.error = None
        self.path = None
        self.writer = None
        self.next_flush = time.monotonic() + 1
        # Explicit limits remain available for small callers. Live capture uses
        # the default disk recorder; neither record count nor payload size rolls over.
        if max_bytes is None and max_records is None:
            from ..paths import home
            folder = home() / "diagnostics"
            folder.mkdir(parents=True, exist_ok=True)
            self.path = folder / f"tcp-session-{uuid.uuid4().hex}.jsonl"
            self.writer = self.path.open("xb", buffering=256 * 1024)

    def record(self, key: tuple, sequence: int, flags: int, payload: bytes, timestamp_ms: int):
        if not payload or (self.max_bytes is not None and len(payload) > self.max_bytes):
            return
        interface, src, sport, dst, dport = key
        row = {"timestamp_ms": timestamp_ms, "interface": interface, "src": src,
               "sport": sport, "dst": dst, "dport": dport,
               "sequence": sequence, "flags": flags, "payload_hex": payload.hex()}
        with self.lock:
            if self.path is not None:
                if self.error:
                    self.discarded += 1
                    return
                data = (json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8")
                try:
                    if self.writer is None:
                        raise OSError("Diagnostic recorder is closed")
                    if self.writer.write(data) != len(data):
                        raise OSError("Incomplete diagnostic disk write")
                    now = time.monotonic()
                    if now >= self.next_flush:
                        self.writer.flush()
                        self.next_flush = now + 1
                except OSError as exc:
                    self.error = str(exc)
                    self.discarded += 1
                    return
                self.count += 1
                self.bytes += len(payload)
                self.spool_bytes += len(data)
                return
            self.rows.append((len(payload), row))
            self.bytes += len(payload)
            while ((self.max_bytes is not None and self.bytes > self.max_bytes)
                   or (self.max_records is not None and len(self.rows) > self.max_records)):
                size, _ = self.rows.popleft()
                self.bytes -= size
                self.discarded += 1

    def snapshot(self, include_rows: bool = True):
        with self.lock:
            if self.path is not None:
                return {"records": self.count, "payload_bytes": self.bytes,
                        "discarded_records": self.discarded, "storage": "disk",
                        "record_limit": None, "disk_bytes": self.spool_bytes,
                        "error": self.error}, []
            return {"records": len(self.rows), "payload_bytes": self.bytes,
                    "discarded_records": self.discarded}, ([dict(row) for _, row in self.rows] if include_rows else [])

    def archive_payloads(self, archive):
        """Export a fixed prefix while capture can continue appending to disk."""
        with self.lock:
            # Flush before selecting the exported prefix. Later appends can
            # remain buffered without changing the fixed byte count below.
            if self.writer is not None:
                try:
                    self.writer.flush()
                except OSError as exc:
                    self.error = str(exc)
                    raise
            counts, rows = self._archive_snapshot()
            size = self.spool_bytes
        with archive.open("tcp-payloads.jsonl", "w", force_zip64=True) as target:
            if self.path is not None:
                with self.path.open("rb") as source:
                    while size:
                        chunk = source.read(min(size, 1024 * 1024))
                        if not chunk:
                            raise OSError("Diagnostic recording ended before its recorded byte count")
                        target.write(chunk)
                        size -= len(chunk)
            else:
                for row in rows:
                    target.write((json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8"))
        return counts

    def _archive_snapshot(self):
        # Caller holds lock; do not reenter snapshot's lock.
        if self.path is not None:
            return {"records": self.count, "payload_bytes": self.bytes,
                    "discarded_records": self.discarded, "storage": "disk",
                    "record_limit": None, "disk_bytes": self.spool_bytes,
                    "error": self.error}, []
        return {"records": len(self.rows), "payload_bytes": self.bytes,
                "discarded_records": self.discarded}, [dict(row) for _, row in self.rows]

    def release(self, remove=False):
        """Close a replaced recorder; remove raw data only after a successful archive."""
        with self.lock:
            if self.writer is not None:
                try:
                    self.writer.close()
                except OSError as exc:
                    self.error = str(exc)
                finally:
                    self.writer = None
            if remove and not self.error and self.path is not None:
                self.path.unlink(missing_ok=True)


class RecordingSwitch:
    """Where a running capture sends its raw TCP segments. The runner attaches a Recorder, or
    detaches it, while the capture runs: ticking Record TCP payloads during a capture records
    from then on, unticking it stops (what was recorded stays for the diagnostic ZIP)."""
    __slots__ = ("recorder",)

    def __init__(self, recorder: Recorder | None = None):
        self.recorder = recorder

    def record(self, *segment) -> None:
        recorder = self.recorder
        if recorder is not None:
            recorder.record(*segment)



def _overlay_log_tail() -> str:
    """The end of ``logs/overlay.log`` (the overlay watchdog's notes), or an empty string."""
    try:
        from ..overlay_health import OverlayLog
        from ..paths import logs_dir
        return OverlayLog(logs_dir() / "overlay.log").tail()
    except Exception:
        return ""


def _native_log_tail() -> str:
    """The end of ``logs/native.log`` (the errors the native interface's windows met, 0.2.503), or an empty string."""
    try:
        from ..overlay_health import OverlayLog
        from ..paths import logs_dir
        return OverlayLog(logs_dir() / "native.log").tail()
    except Exception:
        return ""

def export(status: dict, recorder: Recorder | None):
    from .. import __version__
    from ..paths import home
    folder = home() / "diagnostics"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"meter-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}.zip"
    # Omit the display snapshot containing character names. Payloads, if opted in,
    # remain raw and may themselves contain identifying game/network information.
    metadata = {"app_version": __version__, "source": status.get("source"),
                "running": status.get("running"), "error": status.get("error"),
                "capture": status.get("diagnostics") or {},
                "catalog_coverage": status.get("catalog_coverage"),
                "automatic_context": status.get("automatic_context"),
                "automatic_metadata": status.get("automatic_metadata")}
    capture = metadata.get("capture") or {}
    marks = [m for m in (status.get("marks") or []) if isinstance(m, dict)]
    metadata["marks"] = marks
    # The roadmap moments Roadmap diagnostics noted (0.2.559): why the capture was uploaded, and where to look.
    metadata["roadmap"] = [r for r in (status.get("roadmap") or []) if isinstance(r, dict)]
    summary = (f"Aion 2 Calc {__version__} capture diagnostics\n"
               f"Source: {metadata['source']}\nRunning: {metadata['running']}\n"
               f"Capture state: {capture.get('state', 'unavailable')}\n"
               f"Packets observed: {capture.get('packets', 'unavailable')}\n"
               f"Payload packets: {capture.get('payload_packets', 'unavailable')}\n"
               f"Decoded events: {capture.get('decoded_events', 'unavailable')}\n"
               f"Retained effects: {capture.get('retained_effects', 'unavailable')}\n"
               f"Retained telemetry: {capture.get('retained_telemetry', 'unavailable')}\n"
               f"Shutdown payloads decoded: {capture.get('shutdown_drained_payloads', 'not recorded')}\n"
               f"Shutdown payloads discarded: {capture.get('shutdown_discarded_payloads', 'not recorded')}\n"
               f"Decoder failures: {capture.get('decoder_errors', 'not recorded')}\n"
               f"Shutdown drain deadline reached: {capture.get('shutdown_drain_timed_out', False)}\n"
               f"Capture error: {metadata['error'] or 'none reported'}\n"
               f"Display error: {capture.get('status_error') or 'none reported'}\n"
               f"Raw TCP recording: {'enabled' if recorder is not None else 'disabled; tcp-payloads.jsonl is intentionally empty (tick Record TCP payloads on the Live Meter page to record)'}\n"
               f"Labelled moments: {len(marks)} (marks.jsonl: what the player saw and when, on the capture's clock)\n"
               "Read diagnostics.json for full counters and pipeline/status details.\n"
               "This ZIP does not contain a decoded combat session or character-build snapshot.\n")
    partial = path.with_suffix(".zip.part")
    overlay_log = _overlay_log_tail()
    native_log = _native_log_tail()
    with zipfile.ZipFile(partial, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        if recorder:
            recording = recorder.archive_payloads(archive)
        else:
            recording = {"records": 0, "raw_recording_enabled": False}
            archive.writestr("tcp-payloads.jsonl", "")
        recording["raw_recording_enabled"] = recorder is not None
        metadata["recording"] = recording
        archive.writestr("capture-summary.txt", summary)
        archive.writestr("marks.jsonl", "".join(json.dumps(m, separators=(",", ":")) + "\n" for m in marks))
        archive.writestr("diagnostics.json", json.dumps(metadata, indent=2))
        archive.writestr("README.txt", "TCP payloads are recorded only while Record TCP payloads is ticked (Live Meter page):\n"
                         "every capture records then, however it was started, from the moment the box was ticked.\n"
                         "Live capture records the full session to disk without a record or size cap.\n"
                         "Recording is limited by available disk space; check diagnostics.json for write errors.\n"
                         "Raw payloads may contain character names, IP addresses and other network traffic.\n"
                         "Review before sharing. Nothing is uploaded automatically.\n"
                         "These are original TCP segments: use sequence numbers to reassemble each direction.\n"
                         "overlay.log, when present, is the overlay watchdog's log: an overlay that went blank or\n"
                         "stopped answering, and what was done about it.\n"
                         "native.log, when present, holds the errors the app's native windows met (the app's window,\n"
                         "the overlay and its other windows), each with its traceback.\n"
                         "marks.jsonl holds the moments the player marked (Live Meter page or the Mark moment hotkey) and the\n"
                         "candidates the app offered (kind candidate; status pending, confirmed or dismissed, 0.2.366): the\n"
                         "time (UTC and epoch ms, the same clock as the TCP rows), a label (shield, interrupt, miss, mitigation,\n"
                         "hot, pvp, mechanic, other, hotkey), a note, and the fight the meter showed at that moment.\n")
        if overlay_log:
            archive.writestr("overlay.log", overlay_log)
        if native_log:
            archive.writestr("native.log", native_log)
    # Verify small metadata entries before publishing; do not reread a potentially
    # unlimited raw recording just to validate these required diagnostic files.
    with zipfile.ZipFile(partial, "r") as archive:
        for name in ("capture-summary.txt", "diagnostics.json", "README.txt"):
            if archive.getinfo(name).file_size <= 0 or not archive.read(name):
                raise OSError(f"Diagnostic export is missing nonempty {name}")
        written = json.loads(archive.read("diagnostics.json"))
        if not written.get("app_version") or not isinstance(written.get("capture"), dict):
            raise OSError("Diagnostic export metadata validation failed")
    os.replace(partial, path)
    from urllib.parse import quote
    return {"file": str(path), **recording, "size_bytes": path.stat().st_size,
            "capture_packets": capture.get("packets"), "decoded_events": capture.get("decoded_events"),
            "retained_effects": capture.get("retained_effects"),
            "contents": ["capture-summary.txt", "diagnostics.json", "tcp-payloads.jsonl", "marks.jsonl", "README.txt"]
            + (["overlay.log"] if overlay_log else []) + (["native.log"] if native_log else []),
            "download_url": "/api/meter/diagnostics?name=" + quote(path.name)}


def open_folder():
    """Open only the fixed local diagnostics folder; no user-supplied path."""
    import subprocess
    import sys
    from ..paths import home
    folder = home() / "diagnostics"
    folder.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        os.startfile(str(folder))
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(folder)],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"folder": str(folder)}
