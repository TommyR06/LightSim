# NeuroSim V1.5 for LightSim

C++ circuit models from the official [NeuroSim](https://github.com/neurosim/NeuroSim) repository, branch
`2DInferenceV1.5-dev`, commit `9825ef4`, folder `NeuroSIM/`. License: CC BY-NC 4.0 (see the file headers).

LightSim adds `setup.py`, this file and `python/` (the Python binding), and changes five official files.

## Corrections to general NeuroSim bugs

Marked `TR_Claude` in the code. All are still in V1.5-dev (checked at commit `9825ef4`). Each one also has its own
branch, `neurosim-fix/...`, for a future pull request. The first three came with V1.4, so they were needed after our
upgrade from V1.3. The last one is also in V1.3.

| File | Problem in the official code | Correction |
|---|---|---|
| `Buffer.cpp`, `Initialize` | V1.4 added a sense amplifier to the SRAM buffer, but its load capacitance `capLoad` is never computed. Read latency and energy are random, sometimes infinite. | Call `senseAmp.CalculateArea()`. |
| `Buffer.cpp`, `CalculatePower` | The write energy uses `cell.capSRAMCell`, which only `SubArray` sets. The energy to flip the stored bits can be missing. | Use the buffer's own `capSRAMCell`. |
| `formula.cpp`, `CalculateTransconductance` | Uses `2*heightFin + widthFin`, but `heightFin` is not set at 5 and 3 nm. | Use `effective_width`, the same quantity, which is set at every FinFET node. |
| `SubArray.h` | The flag `FPGA` is never set, but `Mux` uses it to choose the transistor widths. Area and clock period of the chip are random. | Set it to `false`. |

The two `Buffer.cpp` problems only appear with SRAM buffers. LightSim uses them; NeuroSim's default is register files.
The `formula.cpp` problem changes the sense amplifier latency, so in the buffer it is hidden until `capLoad` is fixed.
The `SubArray.h` problem affects default NeuroSim runs, but not LightSim, which does not use `SubArray`.

## Changes needed only by LightSim

Marked `LightSim` in the code.

- `Param.h`, `Param.cpp`: the technology node and temperature are constructor arguments. The defaults are the official
  values (22 nm, 300 K), so the standalone program is not affected.
- `python/neurosim.cpp`: `configure()` sets `synchronous = false`, to get latencies in seconds. This is only for the
  Python module. NeuroSim settings are global: code that shares a Python process with LightSim shares them too.

## Effect on normal NeuroSim use

The standalone program was compared with the official one on a three-layer network. With the default register file
buffers (22 nm RRAM, 5 nm SRAM) the output is identical when the official program happens to read `FPGA` as false. If
not, the official chip area and clock period change; ours do not. With SRAM buffers (22 and 5 nm) the corrected buffer
results, and the totals that include them, also change.

To see the exact changes: `git log -p -- NeuroSim`. The first V1.5 commit holds the unmodified code.

Build from the repo root:

```bash
pip install --no-build-isolation ./NeuroSim   # Python module used by LightSim
make -C NeuroSim                              # optional: standalone NeuroSim program
```
