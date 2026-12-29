# NeuroSim V1.5 for LightSim

C++ circuit models from the official [NeuroSim](https://github.com/neurosim/NeuroSim) repository, branch
`2DInferenceV1.5-dev`, commit `9825ef4`, folder `NeuroSIM/`. License: CC BY-NC 4.0 (see the file headers).

LightSim adds `setup.py`, this file and `python/` (the Python binding), and changes four official files.

## Corrections needed after the upgrade from V1.3 to V1.5

General NeuroSim bugs, marked `TR_Claude` in the code. V1.3 does not have them; they came with V1.4 and are still in
V1.5-dev (checked at commit `9825ef4`).

| File | Problem in the official code | Correction |
|---|---|---|
| `Buffer.cpp`, `Initialize` | V1.4 added a sense amplifier to the SRAM buffer, but its load capacitance `capLoad` is never computed. Read latency and energy are random, sometimes infinite. | Call `senseAmp.CalculateArea()`. |
| `Buffer.cpp`, `CalculatePower` | The write energy uses `cell.capSRAMCell`, which only `SubArray` sets. The energy to flip the stored bits can be missing. | Use the buffer's own `capSRAMCell`. |
| `formula.cpp`, `CalculateTransconductance` | Uses `2*heightFin + widthFin`, but `heightFin` is not set at 5 and 3 nm. | Use `effective_width`, the same quantity, which is set at every FinFET node. |

The two `Buffer.cpp` problems only appear with SRAM buffers. LightSim uses them; NeuroSim's default is register files.

## Changes needed only by LightSim

Marked `LightSim` in the code.

- `Param.h`, `Param.cpp`: the technology node and temperature are constructor arguments. The defaults are the official
  values (22 nm, 300 K), so the standalone program is not affected.
- `python/neurosim.cpp`: `configure()` sets `synchronous = false`, to get latencies in seconds. This is only for the
  Python module. NeuroSim settings are global: code that shares a Python process with LightSim shares them too.

## Effect on normal NeuroSim use

The standalone program was compared with the official one on a three-layer network. With the default register file
buffers the output is identical (22 nm RRAM, 7 and 5 nm SRAM). With SRAM buffers only the corrected buffer energy, and
the totals that include it, change (22 and 5 nm).

To see the exact changes: `git log -p -- NeuroSim`. The first V1.5 commit holds the unmodified code.

Build from the repo root:

```bash
pip install --no-build-isolation ./NeuroSim   # Python module used by LightSim
make -C NeuroSim                              # optional: standalone NeuroSim program
```
