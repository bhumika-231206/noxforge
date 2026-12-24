# Protocol 1 • thread sweep

1. Plug in your machine. Close other inference clients. Keep the same power mode, drivers, cooling and GPU offload across trials.
2. Run `python noxforge.py bench MODEL --threads 2 4 8 --runs 5 --out run.json`. Use a fresh filename. Choose counts appropriate for your CPU.
3. Repeat with the order reversed and a second filename to check thermal drift. Keep both runs.
4. Compare only matching model digests, runtime versions and protocol settings. Note any throttling or background work. Similar medians with overlapping samples are inconclusive.

The workload asks for a list of network protocols. Each request starts a new conversation with a 2048-token context, seed 42, temperature 0 and a 128-token generation cap. The runtime can cache prompts or stop early. One warm-up is excluded per profile. Each rate equals generated tokens × 1,000,000,000 / evaluation nanoseconds. Median rates exclude prompt time. Wall time includes it. This protocol measures neither accuracy nor time to first token.

Thread counts are requests. The backend may ignore them, especially on GPU. Record CPU, RAM, GPU, VRAM, quantization, backend and observed offload manually. Mark unknown details explicitly.

Inspect JSON before sharing. It includes a model name and digest, OS family, architecture and logical CPU count. Remove private identifiers. Open a hardware report with the two median tables and note any redactions. Never upload weights, personal logs or conversations.

Run `python noxforge.py summary run.json` to print a Markdown table without starting Ollama. It shows only the requested threads, sample count and recorded median tok/s, in sweep order. Missing measurements appear as `n/a`. The command does not change the JSON file.

## Scope

Only the native Ollama profile implements Protocol 1. The v1 chat API does not expose equivalent thread controls or generation counters here. Do not mix wall-time estimates with native evaluation rates. See [hardware targets](SUPPORT.md) and [upcoming measurements](ROADMAP.md).
