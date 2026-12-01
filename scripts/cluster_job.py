#!/usr/bin/env python3
"""Lightweight CLI to control and submit jobs to the SUTD AI Mega Edu Cluster via JupyterHub API.

Reads JUPYTERHUB_URL, JUPYTERHUB_USER, and JUPYTERHUB_TOKEN from .env (or environment).
Uses only Python stdlib + aiohttp (already installed in .venv).
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import shlex
import sys
import uuid
from pathlib import Path
from typing import Any

import aiohttp


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        os.environ.setdefault(key, val)


def get_config() -> tuple[str, str, str]:
    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root / ".env")
    url = os.environ.get("JUPYTERHUB_URL", "").rstrip("/")
    user = os.environ.get("JUPYTERHUB_USER", "").strip()
    token = os.environ.get("JUPYTERHUB_TOKEN", "").strip()
    if not url or not user or not token:
        sys.exit(
            "Missing JUPYTERHUB_URL, JUPYTERHUB_USER, or JUPYTERHUB_TOKEN in .env or environment."
        )
    return url, user, token


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"token {token}"}


def ws_base(url: str) -> str:
    if url.startswith("https://"):
        return "wss://" + url[len("https://") :]
    if url.startswith("http://"):
        return "ws://" + url[len("http://") :]
    return url


async def cmd_status(session: aiohttp.ClientSession, url: str, user: str) -> int:
    async with session.get(f"{url}/hub/api/user") as resp:
        resp.raise_for_status()
        info = await resp.json()

    server = (info.get("servers") or {}).get("", {})
    ready = server.get("ready", False)
    opts = server.get("user_options") or {}
    print(f"User:    {info.get('name')}")
    print(f"Ready:   {ready}")
    print(f"Profile: {opts.get('profile', 'N/A')}")
    print(f"Image:   {opts.get('image', 'N/A')}")
    print(f"Started: {server.get('started', 'N/A')}")

    if ready:
        async with session.get(f"{url}/user/{user}/api/status") as sresp:
            if sresp.status == 200:
                st = await sresp.json()
                print(
                    f"Server:  kernels={st.get('kernels')}, connections={st.get('connections')}, "
                    f"last_activity={st.get('last_activity')}"
                )
    return 0


async def cmd_start(
    session: aiohttp.ClientSession, url: str, user: str, profile: str | None, image: str | None
) -> int:
    payload: dict[str, Any] = {}
    if profile:
        payload["profile"] = profile
    if image:
        payload["image"] = image
    async with session.post(f"{url}/hub/api/users/{user}/server", json=payload) as resp:
        if resp.status in (201, 202, 400):
            text = await resp.text()
            print(f"Start request returned HTTP {resp.status}: {text or 'OK'}")
            return 0
        resp.raise_for_status()
    return 0


async def cmd_stop(session: aiohttp.ClientSession, url: str, user: str) -> int:
    async with session.delete(f"{url}/hub/api/users/{user}/server") as resp:
        if resp.status in (202, 204):
            print(f"Server stop requested (HTTP {resp.status}).")
            return 0
        text = await resp.text()
        print(f"HTTP {resp.status}: {text}", file=sys.stderr)
        return 1


async def exec_python_on_cluster(
    session: aiohttp.ClientSession, url: str, user: str, code: str
) -> int:
    async with session.post(f"{url}/user/{user}/api/kernels", json={}) as resp:
        if resp.status != 201:
            text = await resp.text()
            raise RuntimeError(f"Failed to start kernel (HTTP {resp.status}): {text}")
        kernel = await resp.json()
    kernel_id = kernel["id"]

    try:
        ws_url = f"{ws_base(url)}/user/{user}/api/kernels/{kernel_id}/channels"
        session_id = str(uuid.uuid4())
        msg_id = str(uuid.uuid4())
        req = {
            "header": {
                "msg_id": msg_id,
                "username": user,
                "session": session_id,
                "msg_type": "execute_request",
                "version": "5.3",
            },
            "parent_header": {},
            "metadata": {},
            "content": {
                "code": code,
                "silent": False,
                "store_history": False,
                "user_expressions": {},
                "allow_stdin": False,
            },
            "channel": "shell",
        }

        exit_code = 0
        got_reply = False
        got_idle = False

        async with session.ws_connect(ws_url) as ws:
            await ws.send_json(req)
            async for ws_msg in ws:
                if ws_msg.type != aiohttp.WSMsgType.TEXT:
                    if ws_msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                        break
                    continue
                msg = json.loads(ws_msg.data)
                if msg.get("parent_header", {}).get("msg_id") != msg_id:
                    continue
                mtype = msg.get("msg_type")
                content = msg.get("content", {})
                if mtype == "stream":
                    stream = sys.stderr if content.get("name") == "stderr" else sys.stdout
                    stream.write(content.get("text", ""))
                    stream.flush()
                elif mtype == "error":
                    for line in content.get("traceback", []):
                        sys.stderr.write(line + "\n")
                    sys.stderr.flush()
                    exit_code = 1
                elif mtype == "execute_reply":
                    got_reply = True
                    if content.get("status") != "ok":
                        exit_code = 1
                elif mtype == "status" and content.get("execution_state") == "idle":
                    got_idle = True

                if got_reply and got_idle:
                    break

        return exit_code
    finally:
        await session.delete(f"{url}/user/{user}/api/kernels/{kernel_id}")


async def cmd_run(session: aiohttp.ClientSession, url: str, user: str, command: str) -> int:
    py_code = (
        "import subprocess, sys\n"
        f"p = subprocess.Popen(['bash', '-lc', {command!r}], "
        "stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)\n"
        "out, err = p.communicate()\n"
        "if out: sys.stdout.write(out)\n"
        "if err: sys.stderr.write(err)\n"
        "if p.returncode != 0:\n"
        "    raise SystemExit(p.returncode)\n"
    )
    return await exec_python_on_cluster(session, url, user, py_code)


async def cmd_submit(
    session: aiohttp.ClientSession, url: str, user: str, name: str, command: str, workdir: str
) -> int:
    safe_name = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
    if workdir == "~":
        cd_expr = 'cd "$HOME"'
    elif workdir.startswith("~/"):
        cd_expr = f'cd "$HOME"/{shlex.quote(workdir[2:])}'
    else:
        cd_expr = f"cd {shlex.quote(workdir)}"
    wrapper = (
        f"set -e; mkdir -p ~/jobs; {cd_expr}; "
        f"nohup bash -lc {shlex.quote(command)} > ~/jobs/{safe_name}.log 2>&1 < /dev/null & "
        f"PID=$!; echo $PID > ~/jobs/{safe_name}.pid; "
        f"echo \"Submitted job '{safe_name}' (PID $PID) -> ~/jobs/{safe_name}.log\""
    )
    return await cmd_run(session, url, user, wrapper)


async def cmd_logs(
    session: aiohttp.ClientSession, url: str, user: str, name: str, lines: int
) -> int:
    safe_name = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
    check = (
        f"if [ -f ~/jobs/{safe_name}.pid ]; then "
        f"  PID=$(cat ~/jobs/{safe_name}.pid); "
        f"  if kill -0 $PID 2>/dev/null; then echo \"[status: RUNNING (PID $PID)]\"; "
        f"  else echo \"[status: FINISHED (PID $PID)]\"; fi; "
        f"else echo \"[status: NO PID FILE]\"; fi; "
        f"echo '--- log ---'; "
        f"tail -n {lines} ~/jobs/{safe_name}.log 2>/dev/null || echo '(no log file yet)'"
    )
    return await cmd_run(session, url, user, check)


async def cmd_upload(
    session: aiohttp.ClientSession, url: str, user: str, local_path: str, remote_path: str
) -> int:
    data = Path(local_path).read_bytes()
    payload = {
        "type": "file",
        "format": "base64",
        "content": base64.b64encode(data).decode("ascii"),
    }
    remote = remote_path.lstrip("/")
    async with session.put(f"{url}/user/{user}/api/contents/{remote}", json=payload) as resp:
        if resp.status not in (200, 201):
            text = await resp.text()
            print(f"Upload failed (HTTP {resp.status}): {text}", file=sys.stderr)
            return 1
    print(f"Uploaded {local_path} -> ~/{remote} ({len(data)} bytes)")
    return 0


async def cmd_download(
    session: aiohttp.ClientSession, url: str, user: str, remote_path: str, local_path: str
) -> int:
    remote = remote_path.lstrip("/")
    async with session.get(
        f"{url}/user/{user}/api/contents/{remote}", params={"content": "1", "format": "base64"}
    ) as resp:
        if resp.status != 200:
            text = await resp.text()
            print(f"Download failed (HTTP {resp.status}): {text}", file=sys.stderr)
            return 1
        body = await resp.json()
    raw = base64.b64decode(body["content"])
    dest = Path(local_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    print(f"Downloaded ~/{remote} -> {local_path} ({len(raw)} bytes)")
    return 0


async def main_async(args: argparse.Namespace) -> int:
    url, user, token = get_config()
    timeout = aiohttp.ClientTimeout(total=args.timeout)
    async with aiohttp.ClientSession(headers=auth_headers(token), timeout=timeout) as session:
        if args.subcmd == "status":
            return await cmd_status(session, url, user)
        if args.subcmd == "start":
            return await cmd_start(session, url, user, args.profile, args.image)
        if args.subcmd == "stop":
            return await cmd_stop(session, url, user)
        if args.subcmd == "run":
            return await cmd_run(session, url, user, args.command)
        if args.subcmd == "submit":
            return await cmd_submit(session, url, user, args.name, args.command, args.workdir)
        if args.subcmd == "logs":
            return await cmd_logs(session, url, user, args.name, args.lines)
        if args.subcmd == "upload":
            return await cmd_upload(session, url, user, args.local_path, args.remote_path)
        if args.subcmd == "download":
            return await cmd_download(session, url, user, args.remote_path, args.local_path)
    return 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Control SUTD AI Mega Edu Cluster via JupyterHub API.")
    p.add_argument("--timeout", type=int, default=600, help="HTTP/WS timeout in seconds (default: 600)")
    sub = p.add_subparsers(dest="subcmd", required=True)

    sub.add_parser("status", help="Show server status and active profile")

    p_start = sub.add_parser("start", help="Start JupyterHub server")
    p_start.add_argument("--profile", default=None, help="Server profile slug")
    p_start.add_argument("--image", default=None, help="Container image name")

    sub.add_parser("stop", help="Stop JupyterHub server")

    p_run = sub.add_parser("run", help="Run a synchronous shell command on the cluster")
    p_run.add_argument("command", help="Bash command to execute")

    p_sub = sub.add_parser("submit", help="Submit a detached background job (logs to ~/jobs/<name>.log)")
    p_sub.add_argument("name", help="Job name")
    p_sub.add_argument("command", help="Bash command to run in the background")
    p_sub.add_argument("--workdir", default="~", help="Working directory on the cluster (default: ~)")

    p_logs = sub.add_parser("logs", help="Check job status and tail its log")
    p_logs.add_argument("name", help="Job name")
    p_logs.add_argument("-n", "--lines", type=int, default=50, help="Number of tail lines (default: 50)")

    p_up = sub.add_parser("upload", help="Upload a local file to cluster HOME")
    p_up.add_argument("local_path", help="Local file path")
    p_up.add_argument("remote_path", help="Path relative to cluster HOME")

    p_dl = sub.add_parser("download", help="Download a file from cluster HOME")
    p_dl.add_argument("remote_path", help="Path relative to cluster HOME")
    p_dl.add_argument("local_path", help="Local destination path")

    return p


if __name__ == "__main__":
    parser = build_parser()
    sys.exit(asyncio.run(main_async(parser.parse_args())))
