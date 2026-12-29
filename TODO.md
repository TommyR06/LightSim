# TODO

Open tasks and questions for LightSim. Tick items when done.

## Upstream pull request

- [x] Push `fix/clean-build` to the fork and open the PR against `O-EDA/LightSim`.
- [ ] After it is merged: merge `upstream/main` into our `main`. Expect small conflicts in
      the `NeuroSim/` files (keep our V1.5 version) and `requirements.txt`.
- [ ] Small PR to LightSim: the H-tree always uses 22 nm wires, whatever `tech_node` says in `config.yml`. `HTree.cpp`
      reads `param->wireWidth` and `param->unitLengthWireResistance`, and `Param.cpp` hardcodes `technode = 22` and
      `wireWidth = 40`. Fixed in our V1.5 version, but upstream (1.3-based) needs its own fix. At 32 nm, correct wires
      alone lower the H-tree latency by about 30%.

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
- [ ] Uninitialised value in official V1.4 and V1.5: `Buffer` uses `senseAmp` latency and energy but never calls
      `senseAmp.CalculateArea()`, which is where `capLoad` is computed. Results are sometimes nonsense (~1e97).
      Fixed in our copy. The 1.3 code is not affected. Report to NeuroSim.
- [ ] Check the wire switching assumption: `interconnect.input_toggle` and `output_toggle` in `config.yml` are 0.5
      (random data, same as the old behaviour). Measure real values once LeNet-5 is trained.
- [ ] Second uninitialised value in official V1.4 and V1.5: `Technology.cpp` never sets `heightFin` at 5 and 3 nm.
      It changes the buffer latency by a few percent. Fixed in our copy (`formula.cpp`: use `effective_width`).
      Report to NeuroSim.
- [ ] `Technology.cpp`, 90 nm LSTP: LightSim has `capIdealGate = 1.5413e-10`, official 1.3 and 1.5 have
      `1.5413e-9`. Probably a typo; affects 90 nm runs only. If confirmed, propose a PR to LightSim.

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

- [ ] Weight DAC energy is charged for every input vector, not once per weight load. Programming latency is charged
      once, and the ADEPT paper programs once per tile. LeNet-5: 7.51 uJ now, 4.07 uJ if charged once.

## Model: weight programming energy (decide before the LeNet-5 training)

- [ ] Separate the energy to program the phases (once per weight load) from the power to hold them (while the weights
      are in use). Both depend on the phase shifter type. Today `MZI.power` is 0 and `TOMZI.thermal_avg_power` is
      never read, so phase shifters cost no energy.
- [ ] Include moving the weights from the buffers to the photonic core (`consider_write_movement_budget` is false).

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
