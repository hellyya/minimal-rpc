# Minimal RPC Server (Python)

A small remote procedure call (RPC) server built from scratch on raw TCP sockets, using only the Python standard library. It was written for York University's ITEC 4100 (Assignment 1); a Java version is in [minimal-rpc-java](https://github.com/hellyya/minimal-rpc-java).

## Features

- **Newline-delimited JSON protocol over TCP**
  - Request: `{"proc": "store", "args": ["city", "Toronto"]}`
  - Response: `{"ok": true, "result": "stored"}` or `{"ok": false, "error": "..."}`
- **Procedures**
  - `echo(msg)`
  - `store(key, value)`
  - `fetch(key)`
  - `add(key, amount)`: atomic increment
- **One thread per client.** A lock around the shared key-value dictionary prevents lost updates when clients write at the same time. The `USE_LOCK` flag can switch the lock off to demonstrate the race condition.
- **Buffered message parsing**, so partial or multiple messages in a single `recv` are handled correctly.
- **Logging:** every call is printed to the console with a timestamp, procedure, arguments and result.
- **Clear error replies** for unknown procedures, wrong argument counts and missing keys.

## Run

```bash
python3 myserver.py          # listens on 127.0.0.1:9000
```

Test it with any TCP client, for example:

```bash
echo '{"proc":"echo","args":["hello"]}' | nc 127.0.0.1 9000
```
