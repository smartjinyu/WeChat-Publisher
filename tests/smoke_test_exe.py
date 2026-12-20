"""Smoke test for the built PyInstaller WeChat-Publisher executable."""

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def main():
    exe = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist/WeChat-Publisher/WeChat-Publisher.exe")
    if not exe.exists():
        raise FileNotFoundError(f"Built executable not found: {exe}")

    port = 5299
    proc = subprocess.Popen(
        [str(exe), "--no-browser", "--port", str(port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    try:
        deadline = time.time() + 30
        last_err = None
        while time.time() < deadline:
            if proc.poll() is not None:
                out = proc.stdout.read() if proc.stdout else ""
                raise RuntimeError(
                    f"Executable exited early with code {proc.returncode}:\n{out}"
                )
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/settings", timeout=2) as resp:
                    body = resp.read().decode("utf-8")
                    data = json.loads(body)
                    assert resp.status == 200 and isinstance(data, dict)
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/wechat/credential/status", timeout=2) as resp:
                    assert resp.status == 200
                print(f"EXE SMOKE TEST PASSED: {exe} responded HTTP 200 on port {port}")
                return
            except Exception as e:
                last_err = e
                time.sleep(0.5)

        raise TimeoutError(f"Executable did not respond within 30s (last error: {last_err})")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    main()
