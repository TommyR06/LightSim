# TODO

Open tasks and questions for LightSim. Tick items when done.

## Pull requests for LightSim

Rule: a fix that deserves a pull request also gets its own branch, with only that fix, based on the unmodified upstream
code. LightSim: from `upstream/main`, named `fix/...`. NeuroSim: from `707afd0`, named `neurosim-fix/...`. If the pull
request is not open yet, list the branch in this file.

- [x] Push `fix/clean-build` to the fork and open the PR against `O-EDA/LightSim`.
- [ ] After it is merged: merge `upstream/main` into our `main`. Expect small conflicts in
      the `NeuroSim/` files (keep our V1.5 version) and `requirements.txt`.
- [ ] Small PR to LightSim: the H-tree always uses 22 nm wires, whatever `tech_node` says in `config.yml`. `HTree.cpp`
      reads `param->wireWidth` and `param->unitLengthWireResistance`, and `Param.cpp` hardcodes `technode = 22` and
      `wireWidth = 40`. Fixed in our V1.5 version, but upstream (1.3-based) needs its own fix, so there is no
      branch yet. At 32 nm, correct wires alone lower the H-tree latency by about 30%.

## Build and environment

- [x] **Make `MZI.py` use the module we build.** It puts `NeuroSim/` first on `sys.path`, so it loads the
      `.so` committed by upstream instead of the pip-installed module. Until this is fixed, C++ changes have
      no effect on the simulation. Done by deleting that `.so`; the smoke test guards against its return.
- [x] Stop tracking the committed build outputs: `NeuroSim/neurosim.cpython-38-x86_64-linux-gnu.so` and
      `NeuroSim/build/` (47 files). `.gitignore` does not affect files that are already tracked.
- [x] Smoke test: add an `import neurosim` check, and check that it loads our build, not the committed `.so`.
- [x] Smoke test: correct the "up to 15 minutes" comment. The default LeNet-5 run takes about 2 seconds, so
      consider running it by default.
- [x] Save the default LeNet-5 output as a baseline and compare against it after model changes.
- [x] Push `setup/devcontainer` to the fork. It currently exists only on this machine.

- [x] Test LightSim with Python 3.11 (needed by NeuroSim V1.5 and by current PyTorch builds for AMD GPUs).
      All pinned packages have Python 3.11 builds. Needs changes in `.devcontainer/` and the smoke test.
- [ ] Check whether the PC's AMD GPU (Radeon 860M, gfx1152) can be used from WSL2 and the devcontainer
      through ROCm (librocdxg). Optional: everything must also run on the CPU.

## NeuroSim V1.5

LightSim runs on the V1.5 C++ code (`2DInferenceV1.5-dev`, commit `9825ef4`); see `NeuroSim/readme.md`.
Default LeNet-5 run compared with 1.3: latency 11.35 -> 7.21 us, energy 7.518 -> 7.505 uJ, area unchanged.

- [x] Decide how and when to move from the current 1.3-based copy to V1.5.
- [x] Units: V1.5 sets `param->synchronous = true`, so latencies are returned in clock cycles, but LightSim
      expects seconds. Decide whether to set it to false or convert.
- [x] Missing inputs: the V1.5 `Buffer` reads `widthAccessCMOS`, `widthSRAMCellNMOS`, `widthSRAMCellPMOS` and
      `minSenseVoltage` from `MemCell`, which LightSim never sets. Read latency becomes NaN.
- [ ] Check the wire switching assumption: `interconnect.input_toggle` and `output_toggle` in `config.yml` are 0.5
      (random data, same as the old behaviour). Measure real values once LeNet-5 is trained.
- [ ] `Technology.cpp`, 90 nm LSTP: LightSim has `capIdealGate = 1.5413e-10`, official 1.3 and 1.5 have
      `1.5413e-9`. Probably a typo; affects 90 nm runs only. If confirmed, propose a PR to LightSim.

## Pull requests for the official NeuroSim repository

None of these is reported there yet (checked 2026-12-29). All are fixed in our copy; details in `NeuroSim/readme.md`.
Each branch holds one commit on top of `707afd0` (unmodified V1.5), so `git show <branch>` is the whole change.

- [ ] Open PR: `neurosim-fix/buffer-sense-amp-cap`. `capLoad` is never computed (V1.4 and later, SRAM buffers).
- [ ] Open PR: `neurosim-fix/buffer-write-energy`. `cell.capSRAMCell` is not set (V1.4 and later, SRAM buffers).
- [ ] Open PR: `neurosim-fix/finfet-transconductance`. `heightFin` is not set at 5 and 3 nm (V1.4 and later).
      Its effect on the buffer is only visible together with `buffer-sense-amp-cap`.
- [ ] Open PR: `neurosim-fix/subarray-fpga-flag`. The flag that selects the multiplexer size is never set (also in
      V1.3). It affects default runs.

To move a branch to a fork of NeuroSim, whose folder is `NeuroSIM/`:
`git format-patch -1 --relative=NeuroSim --stdout <branch>`, then in the fork `git am --directory=NeuroSIM`.

## Mixed photonic and IMC chips

- [ ] Goal: some layers on photonic cores (LightSim), others on IMC arrays (NeuroSim). NeuroSim's settings are global,
      so decide how to keep them apart: separate processes, or call `configure()` before each part.
- [ ] Turn the comparison between our standalone NeuroSim and the official one into a test in `tests/`.

## Accuracy simulation

- [ ] Design rule: run on the CPU by default, detect a GPU automatically and use it when present (NVIDIA on an HPC
      cluster, possibly AMD). No hard-coded `cuda` calls. The cluster may need Apptainer instead of Docker: check.
- [ ] Build an accuracy simulation for photonic hardware, following the modular structure of NeuroSim V1.5.
      It must support training later, to compensate for photonic non-idealities.
- [ ] Train LeNet-5 (MNIST) and VGG8 (CIFAR-10) ourselves; V1.5 does not ship the CIFAR weights.

## Model: likely bugs

- [ ] `print_PPA` in `src/MZI_ADEPT/MZI.py`: "Compute efficiency TOPS/mm^2" divides by energy instead of
      latency, so it repeats TOPS/W/mm^2. LeNet-5 prints 0.00131; expected about 0.00087.
      Propose upstream as a separate PR.

## Model: rework the weight programming energy

Investigate LightSim's modelling strategy first, then decide what to change. Do this before the LeNet-5 training.

NeuroSim's SRAM `Buffer` stores data such as layer outputs. Its write energy is not weight programming, and it stays
valid for a photonic chip. LightSim has its own weight model in `MZI_PTC.CalculatePerformance`:

| Contribution | Today | Default LeNet-5 run |
|---|---|---|
| Weight DACs | Counted, but once per input vector | 4.03 of 7.51 uJ |
| Programming the phase shifters | Zero: `MZI.power` is 0 | 0 |
| Holding the phases (volatile) | Zero: `MZI.power` is 0, `TOMZI.thermal_avg_power` (10 mW) is never read | 0 |
| Moving weights from the buffers | Computed, off by default (`consider_write_movement_budget`) | 0 |

- [ ] Weight DACs: programming latency is charged once per weight load, but energy once per input vector. The ADEPT
      paper (arXiv 2109.01126) programs once per tile, then the DACs are idle. The LightSim paper also separates
      programming energy (`E_we`) from the energy of the matrix-vector operations. Charged once: 4.07 uJ in total.
- [ ] Holding power: include the whole time the weights are held, also while waiting for data. With 10 mW per phase
      shifter the total is already 55.8 uJ, counting only the 10 ns programming and the compute cycles.
- [ ] Phase shifter type in `config.yml`, each with its programming time, programming energy, holding power and area:
      thermo-optic (settles in microseconds, needs holding power), fast electro-optic (about 10 ns), NOEM or
      non-volatile (almost no holding power).
- [ ] Decide whether weight movement should be on by default.
- [ ] Proposed model: weight energy = moving the weights + programming (once per load) + holding power x time held.
- [ ] List the photonic component specifications needed for better energy, latency and area estimates, and which of
      them LightSim ignores or fixes today.

## Model: features

- [ ] `MRR_PTC` cannot be selected: `PhotoPE` always creates `MZI_PTC`, and `PTC_type` in `config.yml` is
      never read. `MRR_PTC` also does not set `laser_power`, which `PhotoPE` needs.

## Questions for the LightSim authors

- [ ] `MZI_PTC.BuildMZIMeshContent` computes mesh insertion loss with `m = num_row_pe` (2). Should it be the
      mesh size, `num_row_sa` (16)? This changes laser power.
- [ ] `MZI_PTC.GraphConstruction` also uses `num_row_pe` to scale modulator and detector height and laser
      power. Is that intended?
- [ ] The README sample output (0.0499 ns, 0.0030 mm², 20032 FPS) does not match the default run
      (11350 ns, 464 mm², 88104 FPS). Which configuration produced it? Its latency and FPS also disagree
      with each other unless the latency is in ms.

## Questions for us

- [ ] Which additions to `CLAUDE.md` do we want? Proposed: the `.so` import order (until fixed), upstream PR
      branches start from `upstream/main`, and run the full simulation after model changes.
