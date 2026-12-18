# Contributing

1. **Cite the manual.** Every constant needs the sentence or figure it came from (comment or `docs/models.md`).
2. **Never extrapolate across models.** If a manual is silent, add a row to Known gaps in the README.
3. Run the tests before opening a PR: `cd python && PYTHONPATH=. python -m pytest -q`.
4. Hardware captures are the best contribution: attach raw hex frames and the tape-measured distance.

Bugs and integration help: use the issue templates. Private requests (quotes, datasheets): https://erdilrf.com/contact/?utm_source=github&utm_medium=contributing&utm_campaign=erdi-lrf-drivers
