![NoxForge — Which settings work on your machine?](banner.svg)

**[Roadmap](ROADMAP.md) · [Model atlas](MODELS.md) · [Engine support](SUPPORT.md) · [Hardware reports](BENCHMARKS.md)**

> **CLI preview** — Ollama plus local v1 presets for llama.cpp, LM Studio and vLLM. Protocol tests use simulated servers. Real hardware reports welcome.


<p align="center"><b>Local chat · Hardware benchmarks · Community experiments</b></p>
<p align="center"><a href="README.fr.md">Français</a> · <a href="#quick-start">Quick start</a> · <a href="BENCHMARKS.md">Test protocol</a> · <a href="CONTRIBUTING.md">Get involved</a> · <a href="LICENSE">Apache 2.0</a></p>

# How many threads does your model need?

A laptop running on four CPU threads might beat the same laptop running on eight. NoxForge lets you try both, see the median generation speed and keep the raw measurements. Then use the same local model to ask questions about a file.

**Early CLI preview** · Python 3.10+ · No pip dependencies · No account or automatic uploads

## Choose your engine

| Engine | List available IDs | Text chat + file | Thread benchmark |
|---|---|---|---|
| Ollama | `python noxforge.py models` | Yes | Yes |
| llama.cpp | `python noxforge.py models --engine llama.cpp` | v1 | Planned |
| LM Studio | `python noxforge.py models --engine lmstudio` | v1 | No |
| vLLM | `python noxforge.py models --engine vllm` | v1 | No |

Use the same engine flag for chat. [Commands and troubleshooting](SUPPORT.md). The offline catalog lists candidates, independently of what your server can load.

## Quick start

For this example start [Ollama](https://ollama.com/) with an installed local text model. The client expects its API on 127.0.0.1 port 11434. Use Python 3 as `python3` on Linux or `py` on Windows if needed.

```sh
git clone https://github.com/rafael12g/noxforge.git
cd noxforge
python noxforge.py catalog vision
python noxforge.py models
```

Replace `qwen2.5:3b` below with an exact name from the list. Each command runs independently. Leave chat with `/quit`.

```sh
python noxforge.py chat qwen2.5:3b
python noxforge.py chat qwen2.5:3b --file README.md
python noxforge.py bench qwen2.5:3b --threads 2 4 6 8 --runs 3 --out run.json
```

**Try this first** — Attach the README and ask “Which features can I run today?” The chat keeps turns in memory until you quit. One UTF-8 file up to 16 KiB can accompany the first message. Long inputs may exceed the model context.

## Help us test everyday hardware

Have an older laptop, integrated graphics or a workstation? Run the same workload on two thread counts. Record your hardware and share a [reviewed report](BENCHMARKS.md). A slowdown is useful evidence too.

| What you get | What it means |
| --- | --- |
| Median tok/s | Generation throughput after one warm-up per setting |
| Per-run seconds | Client wait including prompt processing and runtime overhead |
| JSON export | Model digest, runtime version, basic system metadata and raw samples |

The fastest requested setting is reported for this run only. GPU offload and runtime defaults can affect results. No settings are applied permanently.

## Roadmap

| Stage | Scope |
| --- | --- |
| Available now | Four server presets, offline model atlas, text attachments and Ollama thread sweeps |
| Next | Real engine validation, llama-bench import, first-token latency and memory reporting |
| Desktop | Portable SSD library, model picker, streaming chat, PDF and image support |
| Community | Opt-in hardware profiles, reproducible comparisons, offline documentation search |
| Research | Model routing and multi-machine workloads |

[Full milestones and acceptance criteria](ROADMAP.md)

Priorities follow reproducible user reports. All planned features are intended to be free. Models and third-party runtimes retain their own licenses.

## Trust and participation

NoxForge contacts only the loopback API. Your runtime receives the conversation and file contents. Review its network and logging settings before handling private data. [Security policy](SECURITY.md) · [Contribution guide](CONTRIBUTING.md) · [Open issues](https://github.com/rafael12g/noxforge/issues)

Run `python -m unittest -v` without a model. Tests use synthetic responses and provide no hardware performance claims.
