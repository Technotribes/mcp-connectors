"""Builds a one-click .mcpb bundle for one connector.

Usage:  python build_mcpb.py telegram-mcp

It copies only the needed files into a clean folder, so secrets such as .env
can never end up inside the bundle. Then it packs that folder into dist/.
"""

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DUMMY_ENV = {
    "TELEGRAM_BOT_TOKEN": "000000:dummy",
    "TELEGRAM_EXTRA_TOOLS": "all",
    "DISCORD_BOT_TOKEN": "dummy",
    "ENABLE_MANAGE_TOOLS": "true",
    "ENABLE_DANGER_TOOLS": "true",
    "YOUTUBE_API_KEY": "dummy",
    "TWITCH_CLIENT_ID": "dummy",
    "TWITCH_CLIENT_SECRET": "dummy",
    "ANGEL_CLIENT_ID": "dummy",
    "ANGEL_PIN": "0000",
    "ANGEL_TOTP_SECRET": "ABCDEFGHIJKLMNOP",
    "ANGEL_API_KEY": "dummy",
}
SECRET_PATTERNS = [r"[0-9]{8,10}:[A-Za-z0-9_-]{30,}", r"ghp_[A-Za-z0-9]{20,}", r"sk-[A-Za-z0-9]{20,}"]


def read_package_folders(folder):
    """Read the folder names listed under packages in pyproject.toml."""
    text = (folder / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r"packages\s*=\s*\[(.*?)\]", text, re.S)
    return re.findall(r'"([^"]+)"', match.group(1))


def copy_needed_files(folder, stage):
    """Copy the code files and nothing else."""
    for file in folder.glob("*.py"):
        shutil.copy(file, stage / file.name)
    for name in ["pyproject.toml", "README.md"]:
        shutil.copy(folder / name, stage / name)
    shutil.copy(ROOT / "LICENSE", stage / "LICENSE")
    for package in read_package_folders(folder):
        shutil.copytree(folder / package, stage / package, ignore=shutil.ignore_patterns("__pycache__"))


def list_tools(stage):
    """Start the server code once and ask it for its tool names and descriptions."""
    code = (
        "import asyncio, json, server\n"
        "tools = asyncio.run(server.mcp.list_tools())\n"
        "rows = [{'name': t.name, 'description': (t.description or '').strip().splitlines()[0]} for t in tools]\n"
        "print('TOOLS_JSON=' + json.dumps(rows))\n"
    )
    env = {**os.environ, **DUMMY_ENV}
    result = subprocess.run([sys.executable, "-c", code], cwd=stage, env=env, capture_output=True, text=True)
    line = [l for l in result.stdout.splitlines() if l.startswith("TOOLS_JSON=")]
    if not line:
        raise SystemExit("Could not list tools:\n" + result.stderr[-800:])
    return json.loads(line[0][len("TOOLS_JSON="):])


def remove_cache_folders(stage):
    """Delete the __pycache__ folders that appear when the code is started once."""
    for cache in list(stage.rglob("__pycache__")):
        shutil.rmtree(cache)


def write_manifest(folder, stage, tools):
    """Copy manifest.json into the stage and fill in the tool list."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    manifest["tools"] = tools
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def check_for_secrets(stage):
    """Stop if a secret file or a token-like text is in the stage."""
    for file in stage.rglob("*"):
        if file.is_file() and file.name.startswith(".env") and file.name != ".env.example":
            raise SystemExit("Stopped: secret file in bundle: " + file.name)
        if file.is_file() and file.suffix in {".py", ".json", ".md", ".toml"}:
            text = file.read_text(encoding="utf-8", errors="ignore")
            for pattern in SECRET_PATTERNS:
                if re.search(pattern, text):
                    raise SystemExit("Stopped: token-like text found in " + str(file))


def pack(stage, manifest):
    """Pack the stage folder into dist/<name>.mcpb."""
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / (manifest["name"] + ".mcpb")
    cli = os.environ.get("MCPB_CLI", "mcpb")
    subprocess.run([cli, "pack", str(stage), str(out)], check=True)
    return out


def main():
    folder = ROOT / sys.argv[1]
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp) / "bundle"
        stage.mkdir()
        copy_needed_files(folder, stage)
        tools = list_tools(stage)
        remove_cache_folders(stage)
        manifest = write_manifest(folder, stage, tools)
        check_for_secrets(stage)
        out = pack(stage, manifest)
    print("Built", out, "with", len(tools), "tools")


if __name__ == "__main__":
    main()
