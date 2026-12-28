# Tests

| File | Purpose |
|---|---|
| `smoke_test.sh` | Checks the devcontainer, the NeuroSim build and the default simulation |
| `check_reference.py` | Runs `MZI.py` and compares its output with the saved reference |
| `test_neurosim.py` | Checks the `neurosim` module: all technology nodes, units, repeatable results |
| `reference/lenet5_default.txt` | Output of the default LeNet-5 run with NeuroSim V1.5 |

Run everything from the repo root, inside the container:

```bash
bash tests/smoke_test.sh
```

If a model change is meant to alter the results, update the reference and commit it with that change:

```bash
python3 tests/check_reference.py --update
```

The reference shows that results have not changed. It does not show that they are correct.
