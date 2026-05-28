import socket
import threading
import json
import time

_kv = {}
_kv_lock = threading.Lock()                             #prevents two threads from reading and writing the dictionary at the same time, which would cause updates to be silently lost.
USE_LOCK = True

def _echo(args):
    if len(args) !=1:
        return None, "echo requires exactly 1 argument" #failed - no result, error
    return args[0], None                                #worked - result , no error


def _store (args):
    if len(args) != 2:
        return None, "store requires exactly 2 arguments"
    key = args [0]
    value = args[1]
    _kv[key] = value
    return "stored", None
    

def _fetch(args):
    if len(args) !=1:
        return None, "fetch requires exactly 1 argument"
    key = args[0]
    if key not in _kv:
        return None, f"Key not found: '{key}'"
    return _kv[key], None

def _add(args):
    if len(args) !=2:
        return None, "add requires exactly 2 arguments"
    key = args[0]
    amount = args[1]
    if key not in _kv:
        return None, f"key not found: '{key}'"
    _kv[key] += amount
    return _kv[key], None

PROCEDURES = {
    "echo": _echo,
    "store": _store,
    "fetch": _fetch,
    "add": _add,
}

def handle_client(conn, addr):
    buf = ""                                           #collects incoming bytes until a complete \n-terminated message is ready
    with conn:                                         #automatically closes the socket when done
        while True:
            data = conn.recv(4096)
            if not data:
                break                                  # detects client disconnect and stops the thread cleanly
            buf += data.decode("utf-8")

            while "\n" in buf:
                line, buf =buf.split("\n",1)
                line = line.strip()
                if not line:
                    continue

                req = json.loads(line)
                proc = req.get("proc", "")
                args = req.get("args", [])

                ts = time.strftime("%Y-%m-%dT%H:%M:%S")

                if proc not in PROCEDURES:
                    resp = {"ok": False, "error": f"Unknown procedure: '{proc}"}
                else:
                    result, error = PROCEDURES[proc](args)
                    if error:
                        resp = {"ok": False, "error": error}
                    else:
                        resp = {"ok": True, "result":result}

                print(f"{ts} | proc={proc} args={args} | {resp}")
                conn.sendall((json.dumps(resp) + "\n").encode("utf-8"))


def start_server(host="127.0.0.1", port=9000):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((host, port))
    s.listen(64)
    print(f"Server listening on {host}:{port}")
    while True:
        conn, addr = s.accept()
        t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        t.start()

if __name__ == "__main__":
    start_server()