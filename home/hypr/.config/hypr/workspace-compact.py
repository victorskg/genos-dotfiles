#!/usr/bin/env python3
"""Keep occupied workspaces from FIRST upward contiguous (3, 4, 5, ...).

Workspaces below FIRST belong to the monitors and are never renumbered.
Runs after each event that can empty a workspace and moves the windows of
higher workspaces down to fill the gaps.
"""

import json
import os
import socket
import time
from pathlib import Path

FIRST = 3
TRIGGERS = ("closewindow>>", "movewindowv2>>")

runtime = Path(os.environ["XDG_RUNTIME_DIR"])
base = runtime / "hypr" / os.environ["HYPRLAND_INSTANCE_SIGNATURE"]


def call(cmd):
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.connect(str(base / ".socket.sock"))
    try:
        sock.sendall(cmd.encode())
        chunks = []
        while True:
            data = sock.recv(65536)
            if not data:
                break
            chunks.append(data)
    finally:
        sock.close()
    return b"".join(chunks).decode()


def plan(occupied, active_by_monitor):
    """Return (moves, focus) for sorted occupied ids >= FIRST.

    moves maps old id -> new id. focus maps monitor -> new id for monitors
    whose active workspace was renumbered.
    """
    moves = {old: FIRST + i for i, old in enumerate(sorted(occupied)) if old != FIRST + i}
    focus = {mon: moves[ws] for mon, ws in active_by_monitor.items() if ws in moves}
    return moves, focus


def compact():
    clients = json.loads(call("j/clients"))
    monitors = json.loads(call("j/monitors"))
    windows = {}
    for client in clients:
        ws = client["workspace"]["id"]
        if client["mapped"] and ws >= FIRST:
            windows.setdefault(ws, []).append(client["address"])
    active = {mon["name"]: mon["activeWorkspace"]["id"] for mon in monitors}
    moves, focus = plan(windows, active)
    if not moves:
        return
    focused = next((mon["name"] for mon in monitors if mon.get("focused")), None)
    cmds = []
    for old in sorted(moves):
        for address in windows[old]:
            cmds.append(
                "dispatch hl.dsp.window.move({ workspace = "
                f'{moves[old]}, follow = false, window = "address:{address}" }})'
            )
    for mon, ws in focus.items():
        cmds.append(f'dispatch hl.dsp.focus({{ monitor = "{mon}" }})')
        cmds.append(f"dispatch hl.dsp.focus({{ workspace = {ws} }})")
    if focus and focused:
        cmds.append(f'dispatch hl.dsp.focus({{ monitor = "{focused}" }})')
    call("[[BATCH]]" + ";".join(cmds))


def events():
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.connect(str(base / ".socket2.sock"))
    buffer = b""
    while True:
        data = sock.recv(65536)
        if not data:
            return
        buffer += data
        *lines, buffer = buffer.split(b"\n")
        yield [line.decode(errors="replace") for line in lines]


def main():
    for lines in events():
        if any(line.startswith(TRIGGERS) for line in lines):
            time.sleep(0.05)
            compact()


if __name__ == "__main__":
    main()
