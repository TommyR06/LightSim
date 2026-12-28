# LightSim project instructions

## Environment
- Work inside the devcontainer. Python 3.8, user `dev`, home `/home/dev`.
- NeuroSim is built as a Python module with `pip install --no-build-isolation ./NeuroSim`.
  `main` is built with `make -C NeuroSim`.

## Rules
- Make small, reviewable changes. Explain what you changed and why.
- Do not change `requirements.txt` or `.devcontainer/` without asking first.
- Never add tokens, passwords or credentials to any file.
- Before finishing, run `SMOKE_SKIP_SIM=1 bash .devcontainer/smoke_test.sh`.
