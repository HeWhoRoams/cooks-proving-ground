"""
AutoMise Network Launcher — Cook's Proving Ground
Detects your local network IP, mounts the active Cookbook Vault, and boots the AutoMise engine + UI.
"""

import argparse
import os
import socket
import sys
import uvicorn


def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="AutoMise Culinary Engine & Kitchen Companion Server")
    parser.add_argument("--host", default=None, help="Host interface to bind")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind (default: 8000)")
    parser.add_argument("--local", action="store_true", help="Bind strictly to loopback (127.0.0.1) instead of exposing on LAN")
    parser.add_argument("--cookbook-path", default=None, help="Path to local Cookbook Vault directory")
    parser.add_argument("--cookbook-url", default=None, help="Git repository URL of remote Cookbook Vault")
    parser.add_argument("--branch", default=None, help="Git branch for Cookbook Vault (default: main)")
    parser.add_argument("--starter", action="store_true", help="Run with the built-in Starter Cookbook demo recipe")
    args = parser.parse_args()

    if args.cookbook_path:
        os.environ["COOKBOOK_PATH"] = args.cookbook_path
    if args.cookbook_url:
        os.environ["COOKBOOK_GIT_URL"] = args.cookbook_url
    if args.branch:
        os.environ["COOKBOOK_BRANCH"] = args.branch
    if args.starter:
        os.environ["COOKBOOK_PATH"] = os.path.join("examples", "starter_cookbook")

    from web.api.vault import vault
    vault.ensure_ready()
    status = vault.get_status()

    port = args.port
    lan_ip = get_local_ip()

    if args.host:
        bind_host = args.host
    elif args.local:
        bind_host = "127.0.0.1"
    else:
        bind_host = "0.0.0.0"

    print("=" * 65)
    print(f"  {status.cookbook_title.upper()}")
    print("  Powered by AutoMise v5.0")
    print("=" * 65)
    print(f"  Cookbook Mode     : {status.mode.upper()}")
    print(f"  Vault Directory   : {status.vault_root}")
    if status.git_url:
        print(f"  Git Repository    : {status.git_url} ({status.branch} @ {status.commit_sha or 'HEAD'})")
    print("-" * 65)
    print(f"  Local Machine URL : http://localhost:{port}")
    print(f"  Loopback URL      : http://127.0.0.1:{port}")
    if bind_host in ("0.0.0.0", lan_ip):
        print(f"  Network / Phone   : http://{lan_ip}:{port}")
        print(f"  Hostname URL      : http://{socket.gethostname().lower()}.local:{port}")
    print("=" * 65)
    if bind_host in ("0.0.0.0", lan_ip):
        print(f"  Exposed & Live for Cooking Trials on http://{lan_ip}:{port}")
    else:
        print(f"  Serving locally on http://localhost:{port}")
    print("  Press CTRL+C to stop.\n")

    uvicorn.run("web.api.main:app", host=bind_host, port=port, log_level="info")


if __name__ == "__main__":
    main()
