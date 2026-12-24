# Contribute to NoxForge

English and French are welcome. **Tu peux ouvrir une issue ou une pull request en français.** Start by choosing a question you can answer. No paid tools or special hardware required.

| I have… | First contribution | Useful evidence |
|---|---|---|
| Five minutes and Python | Run `python noxforge.py demo` from a fresh checkout | First confusing instruction, OS, Python version and expected output |
| An existing Ollama setup | [Repeat the thread experiment](https://github.com/rafael12g/noxforge/issues/2) | Reviewed comparison table, settings, anomalies and unknowns |
| A different model server | [Check a connection profile](SUPPORT.md) | Engine build, exact model, list, attachment and second-turn results |
| A candidate model | Improve one entry in [the atlas](MODELS.md) | Original model card, exact revision, license and tested capability |
| Python experience | [Choose a small issue](https://github.com/rafael12g/noxforge/labels/good%20first%20issue) | One focused change and a regression test |

## From idea to pull request

1. Check [open issues](https://github.com/rafael12g/noxforge/issues) for overlapping work. For a new dependency, protocol, model download or external connection, describe the tradeoff before implementing it.
2. Fork the repository, clone your fork and create a branch from current main with `git switch -c my-change`.
3. Reproduce the problem with a minimal synthetic example. Keep the core usable with Python 3.10+ and the standard library.
4. Run these checks from the project root. They require no GPU, server or Internet after checkout. Tests use temporary loopback ports.

```sh
python noxforge.py demo
python -m unittest -v
git diff --check
```

5. Update examples and help text when behavior changes. For user-facing changes, update both READMEs or ask for translation help. Keep fixtures synthetic and small. Do not commit raw hardware reports, credentials, weights or private paths.
6. Open a pull request linking the issue. Explain what you ran, what you could not verify and any use of generated patches. Review all submitted code yourself.

## Review and decisions

Maintainers review behavior, test coverage, privacy, compatibility and documentation. Performance claims should include a repeatable comparison and known limitations. Reviewers may ask for a smaller change or additional evidence. No hardware ranking is based on simulated results.

Participation follows the [community guidelines](CODE_OF_CONDUCT.md). Code contributions use [Apache 2.0](LICENSE). Report sensitive issues via [SECURITY.md](SECURITY.md).
