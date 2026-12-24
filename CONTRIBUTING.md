# Contributing

- Open an issue containing a reproducible case, model release, operating point, expected and observed behavior.
- Keep licensed model files, simulation outputs, synthetic tests and proposed experiments distinct.
- Run `python -m unittest -v test_apf` and reproduce the benchmark before changing analysis logic.
- Preserve input CSVs; never silently replace historic measurements or simulations. New generated evidence needs its date, revision, environment and command.
- State assumptions, failed cases, uncertainty and whether evidence is synthetic, simulation, HIL or physical.
- Never include credentials, proprietary libraries, private coursework or other contributors' work without permission. Use the project's MIT license for appropriately licensed original contributions.
- No energized hardware experiments from unreviewed software. This is a simulation research repository.

