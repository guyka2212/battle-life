"""Send Python code to a running Blender through the official Blender Lab "MCP" extension
(Blender 5.1+, Edit > Preferences > Get Extensions > "MCP"), which listens on localhost:9876.

Protocol: one JSON request {"type": "execute", "code": ..., "strict_json": true} terminated by a NUL byte;
the reply is JSON terminated by a NUL byte. The code must set `result = {...}` (a JSON-serialisable dict).

Usage:
    python tools/blender_bridge.py path/to/script.py      # run a file
    python tools/blender_bridge.py -c "import bpy; result={'n': len(bpy.data.objects)}"
"""
import json
import socket
import sys

HOST, PORT = "127.0.0.1", 9876


def run(code: str, timeout: float = 300.0) -> dict:
    with socket.create_connection((HOST, PORT), timeout=timeout) as s:
        s.sendall((json.dumps({"type": "execute", "code": code, "strict_json": False}) + "\0").encode("utf-8"))
        buf = b""
        while not buf.endswith(b"\0"):
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
    return json.loads(buf.rstrip(b"\0").decode("utf-8"))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "-c":
        src = sys.argv[2]
    elif len(sys.argv) == 2:
        src = open(sys.argv[1], encoding="utf-8").read()
    else:
        print(__doc__)
        sys.exit(2)
    reply = run(src)
    print(json.dumps(reply, indent=2))
    sys.exit(0 if reply.get("status") == "ok" else 1)
