# NeuroSim V1.5 for LightSim

C++ circuit models from the official [NeuroSim](https://github.com/neurosim/NeuroSim) repository, branch
`2DInferenceV1.5-dev`, commit `9825ef4`, folder `NeuroSIM/`. License: CC BY-NC 4.0 (see the file headers).

LightSim adds `setup.py`, this file and `python/` (the Python binding), and changes four official files:

- `Param.h`, `Param.cpp`: the technology node and temperature are constructor arguments.
- `Buffer.cpp`: compute the sense amplifier capacitance before it is used, and use the buffer's own SRAM cell
  capacitance for the write energy (the value read from `cell` is never set here).
- `formula.cpp`: `CalculateTransconductance` uses `effective_width`, like the other FinFET formulas. It used the fin
  height, which is not set at 5 and 3 nm.

To see the exact changes: `git log -p -- NeuroSim`. The first V1.5 commit holds the unmodified code.

Build from the repo root:

```bash
pip install --no-build-isolation ./NeuroSim   # Python module used by LightSim
make -C NeuroSim                              # optional: standalone NeuroSim program
```
