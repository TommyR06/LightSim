# TODO

Open tasks and questions for LightSim. Tick items when done.

## Upstream pull request

- [x] Push `fix/clean-build` to the fork and open the PR against `O-EDA/LightSim`.
- [ ] After it is merged: merge `upstream/main` into `setup/devcontainer`. Expect small conflicts in
      `requirements.txt`, `NeuroSim/setup.py`, `NeuroSim/makefile` and `NeuroSim/SubArray_bu.*`.
- [ ] After it is merged or closed: remove the extra folder with `git worktree remove /home/dev/LightSim-pr`.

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
- [ ] Push `setup/devcontainer` to the fork. It currently exists only on this machine.

## Model: likely bugs

- [ ] `print_PPA` in `src/MZI_ADEPT/MZI.py`: "Compute efficiency TOPS/mm^2" divides by energy instead of
      latency, so it repeats TOPS/W/mm^2. LeNet-5 prints 0.00131; expected about 0.00087.
      Propose upstream as a separate PR.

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
