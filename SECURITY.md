# Security policy

The current main branch is an experimental preview. Report sensitive issues privately through GitHub private vulnerability reporting if available. Otherwise open an issue titled “Private contact requested” without technical details and wait for a private channel.

Use a trusted local runtime. The CLI uses a fixed loopback connection without HTTP redirects and rejects known remote model markers. This cannot enforce the runtime's network policy. For offline use, disconnect the network after installing your model and verify the full workflow. Treat model responses as untrusted text. Never execute suggested commands blindly.

No automatic report upload or chat storage is implemented in the client. Terminal history, runtime logs and exported reports can persist. Do not share secrets.
