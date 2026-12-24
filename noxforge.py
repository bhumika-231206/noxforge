"""NoxForge • local chat and thread benchmarks."""
import argparse
import http.client
import json
import os
import platform
import statistics
import time
from pathlib import Path

PORT = 11434
PROMPT = "List 50 common network protocols and briefly explain each one."


def api(path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=300)
    try:
        conn.request("GET" if body is None else "POST", "/api/" + path,
                     None if body is None else json.dumps(body),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama HTTP {response.status} on {path}")
        result = json.load(response)
        if "error" in result:
            raise ValueError("Ollama rejected the request")
        return result
    finally:
        conn.close()


def models():
    return {m["name"]: m for m in api("tags")["models"]
            if "cloud" not in m["name"].lower()}


def check(name):
    if name not in models():
        raise ValueError("Choose an installed model from 'models'.")
    info = api("show", {"model": name})
    if info.get("remote_host") or info.get("remote_model"):
        raise ValueError("Remote models are disabled.")


def attach(path):
    if not path.is_file():
        raise ValueError("Expected a regular UTF-8 file.")
    with path.open("rb") as f:
        data = f.read(16385)
    if len(data) > 16384 or b"\0" in data:
        raise ValueError("Use a UTF-8 text file up to 16 KiB.")
    return data.decode("utf-8")


def ask(name, history, message, options):
    messages = history + [{"role": "user", "content": message}]
    reply = api("chat", {"model": name, "stream": False,
                         "messages": messages, "options": options})
    if not reply.get("done"):
        raise ValueError("Incomplete response")
    return reply


def chat(name, file):
    history = []
    prefix = "Document:\n" + attach(file) + "\nQuestion:\n" if file else ""
    print("New session. /quit to leave.")
    while True:
        line = input("you › ").strip()
        if line == "/quit":
            return
        if not line:
            continue
        message = prefix + line
        answer = ask(name, history, message, {})["message"]["content"]
        print(name, "›", "".join(c for c in answer if c.isprintable() or c in "\n\t"))
        history.extend([{"role": "user", "content": message},
                        {"role": "assistant", "content": answer}])
        prefix = ""


def bench(name, threads, runs):
    if runs < 1 or any(n < 1 for n in threads):
        raise ValueError("Threads and runs must be positive.")
    opts = dict(num_ctx=2048, num_predict=128, seed=42, temperature=0)
    report = dict(protocol=1, model=name, digest=models()[name]["digest"],
                  runtime=api("version")["version"], os=platform.system(),
                  arch=platform.machine(), logical_cpus=os.cpu_count(),
                  options=opts, prompt=PROMPT, profiles=[])
    for n in dict.fromkeys(threads):
        samples = []
        for i in range(runs + 1):
            start = time.perf_counter()
            result = ask(name, [], PROMPT, dict(opts, num_thread=n))
            elapsed = time.perf_counter() - start
            if i:
                count, duration = result["eval_count"], result["eval_duration"]
                if min(count, duration) <= 0:
                    raise ValueError("Invalid runtime counters")
                samples.append(dict(tokens=count, eval_ns=duration,
                                    seconds=elapsed, tps=count * 1e9 / duration))
        median = statistics.median(s["tps"] for s in samples)
        report["profiles"].append(dict(threads=n, median_tps=median, samples=samples))
        print(f"{n:3} threads   {median:7.2f} tok/s")
    best = max(report["profiles"], key=lambda p: p["median_tps"])
    print("Highest median generation rate:", best["threads"], "threads")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models")
    c = sub.add_parser("chat")
    c.add_argument("model")
    c.add_argument("--file", type=Path)
    b = sub.add_parser("bench")
    b.add_argument("model")
    b.add_argument("--threads", nargs="+", type=int, default=[2, 4])
    b.add_argument("--runs", type=int, default=3)
    b.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.cmd == "models":
        print("\n".join(models()) or "No local models found.")
        return
    check(args.model)
    if args.cmd == "chat":
        chat(args.model, args.file)
    else:
        report = bench(args.model, args.threads, args.runs)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                json.dump(report, f, indent=2)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
    except ConnectionRefusedError:
        raise SystemExit("Start Ollama on 127.0.0.1:11434 first.")
    except (OSError, ValueError, KeyError, http.client.HTTPException) as exc:
        raise SystemExit(f"NoxForge: {exc}")
