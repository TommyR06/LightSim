# LightSim project instructions

## Environment
- Work inside the devcontainer. Python 3.11, user `dev`, home `/home/dev`.
- NeuroSim is built as a Python module with `pip install --no-build-isolation ./NeuroSim`.
  `main` is built with `make -C NeuroSim`.

## Rules
- Make small, reviewable changes. Explain what you changed and why.
- Do not change `requirements.txt` or `.devcontainer/` without asking first.
- Never add tokens, passwords or credentials to any file.
- A fix that deserves an upstream pull request also gets its own branch with only that fix, based on the
  unmodified upstream code: `fix/...` from `upstream/main` for LightSim, `neurosim-fix/...` from `707afd0` for
  NeuroSim. List it in `TODO.md` until the pull request is open.
- Tag edits to official NeuroSim files: `TR_Claude:` for general fixes, `LightSim:` for LightSim-only changes.
- Before finishing, run `SMOKE_SKIP_SIM=1 bash .devcontainer/smoke_test.sh`.
