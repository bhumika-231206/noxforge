"""NoxForge • local chat and thread benchmarks."""
import argparse
import http.client
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

PORT = 11434
SERVERS = {"llama.cpp": 8080, "lmstudio": 1234, "vllm": 8000}
PROMPT = "List 50 common network protocols and briefly explain each one."


def api(path, body=None):
    return request(PORT, "/api/" + path, body)


def request(port, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=300)
    try:
        conn.request("GET" if body is None else "POST", path,
                     None if body is None else json.dumps(body),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Local server HTTP {response.status} on {path}")
        result = json.load(response)
        if "error" in result:
            raise ValueError("Local server rejected the request")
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


def v1_models(port):
    rows = request(port, "/v1/models")["data"]
    return [row["id"] for row in rows if isinstance(row["id"], str)
            and row["id"].isprintable() and "cloud" not in row["id"].lower()]


def v1_answer(port, name, history, message):
    payload = {"model": name, "stream": False,
               "messages": history + [{"role": "user", "content": message}]}
    result = request(port, "/v1/chat/completions", payload)
    content = result["choices"][0]["message"]["content"]
    if not isinstance(content, str) or not content.strip():
        raise ValueError("The server returned no text.")
    return content


def catalog(query):
    rows = Path(__file__).with_name("MODELS.md").read_text(encoding="utf-8").splitlines()
    matches = [line for line in rows if line.startswith("| ") and query.casefold() in line.casefold()]
    print("Planning catalog only. Run models to list installed IDs.")
    print("\n".join(matches) or "No match.")


def chat(name, file, port=None):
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
        if port is None:
            answer = ask(name, history, message, {})["message"]["content"]
        else:
            answer = v1_answer(port, name, history, message)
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


def summary(path):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError("Cannot read the benchmark JSON.") from exc
    profiles = report.get("profiles") if isinstance(report, dict) else None
    if (not isinstance(profiles, list) or not profiles
            or type(report.get("protocol")) is not int or report["protocol"] != 1
            or not all(isinstance(p, dict) for p in profiles)):
        raise ValueError("Expected a Protocol 1 report with benchmark profiles.")

    print("| Threads | Samples | Median tok/s |")
    print("| ---: | ---: | ---: |")
    for profile in profiles:
        threads = profile.get("threads")
        samples = profile.get("samples")
        median = profile.get("median_tps")
        count = len(samples) if isinstance(samples, list) else "n/a"
        if type(threads) is not int or threads < 1:
            threads = "n/a"
        rate = "n/a"
        if type(median) in (int, float) and 0 <= median <= sys.float_info.max:
            rate = f"{median:.2f}"
        print(f"| {threads} | {count} | {rate} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("catalog").add_argument("query", nargs="?", default="")
    listing = sub.add_parser("models")
    c = sub.add_parser("chat")
    c.add_argument("model")
    c.add_argument("--file", type=Path)
    for command in (listing, c):
        command.add_argument("--engine", choices=["ollama", *SERVERS], default="ollama")
        command.add_argument("--port", type=int, help="Override the local v1 server port")
    b = sub.add_parser("bench")
    b.add_argument("model")
    b.add_argument("--threads", nargs="+", type=int, default=[2, 4])
    b.add_argument("--runs", type=int, default=3)
    b.add_argument("--out", type=Path)
    s = sub.add_parser("summary", help="Print a Protocol 1 report as Markdown offline")
    s.add_argument("report", type=Path)
    args = parser.parse_args()
    if args.cmd == "summary":
        return summary(args.report)
    if args.cmd == "catalog":
        return catalog(args.query)
    if args.cmd in ("models", "chat"):
        if args.engine != "ollama":
            port = args.port if args.port is not None else SERVERS[args.engine]
            if not 1 <= port <= 65535:
                parser.error("Expected port 1–65535")
            names = v1_models(port)
            if args.cmd == "models":
                print("\n".join(names) or "No models returned.")
                return
            if args.model not in names:
                raise ValueError("Select an exact ID from models with the same engine.")
            return chat(args.model, args.file, port)
        if args.port is not None:
            parser.error("--port requires a v1 engine")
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
        raise SystemExit("Start the selected local server and check its port.")
    except (OSError, ValueError, KeyError, IndexError, TypeError, http.client.HTTPException) as exc:
        raise SystemExit(f"NoxForge: {exc}")
