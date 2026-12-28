"""Checks of the neurosim module.  Run with:  python3 tests/test_neurosim.py"""
import math
import os
import subprocess
import sys
import unittest

import neurosim as ns

NODES = (130, 90, 65, 45, 32, 22, 14, 10, 7, 5, 3, 2, 1)
CLK = 10e9


def results(node):
    """Latency (s) and energy (J) of each module type LightSim uses, at one technology node."""
    param = ns.configure(node)
    inp, tech, cell = ns.InputParameter(), ns.Technology(), ns.MemCell()
    inp.temperature, inp.processNode = 300, node
    inp.transistorType, inp.deviceRoadmap = ns.TransistorType.conventional, ns.DeviceRoadmap.LSTP
    tech.Configure(node, ns.DeviceRoadmap.LSTP, ns.TransistorType.conventional)
    for name in ("widthAccessCMOS", "widthSRAMCellNMOS", "widthSRAMCellPMOS", "minSenseVoltage"):
        setattr(cell, name, getattr(param, name))
    out = {}

    def add(name, module):
        out[name] = (module.readLatency, module.readDynamicEnergy)

    buf = ns.Buffer(inp, tech, cell)
    buf.Configure(128 * 128, 128, 1, param.unitLengthWireResistance, CLK, True)
    buf.CalculateArea(1e-3, 0, ns.AreaModify.NONE)
    buf.CalculateLatency(128, 100, 128, 100)
    buf.CalculatePower(128, 100, 128, 100)
    add("buffer", buf)
    out["buffer write"] = (buf.writeLatency, buf.writeDynamicEnergy)

    bus = ns.Bus(inp, tech, cell)
    bus.Configure(ns.BusMode.HORIZONTAL, 2, 2, 0, 128, 1e-3, 1e-3, CLK)
    bus.CalculateArea(1, True)  # required first: it also sets the capacitances
    bus.CalculateLatency(100)
    bus.CalculatePower(128, 100, True)
    add("bus", bus)

    tree = ns.HTree(inp, tech, cell)
    tree.Configure(2, 2, 0.1, 128, CLK)
    tree.CalculateArea(1e-3, 1e-3, 4)
    tree.CalculateLatency(0, 0, 1, 1, 1e-3, 1e-3, 100)
    tree.CalculatePower(0, 0, 1, 1, 1e-3, 1e-3, 128, 100)
    add("htree", tree)

    adder = ns.AdderTree(inp, tech, cell)
    adder.Configure(4, 8, 16, CLK)
    adder.CalculateArea(0, 1e-4, ns.AreaModify.NONE)
    adder.CalculateLatency(100, 4, 0)
    adder.CalculatePower(100, 4)
    add("adder tree", adder)

    dff = ns.DFF(inp, tech, cell)
    dff.Configure(1024, CLK)
    dff.CalculateArea(1e-4, 0, ns.AreaModify.NONE)
    dff.CalculateLatency(0, 100)
    dff.CalculatePower(100, 1024, False)
    add("dff", dff)
    return out


class NeuroSimTest(unittest.TestCase):
    def test_all_nodes_give_valid_results(self):
        for node in NODES:
            for name, values in results(node).items():
                with self.subTest(node=node, module=name):
                    self.assertTrue(all(math.isfinite(v) and v > 0 for v in values), values)

    def test_latency_is_in_seconds(self):
        # 100 reads of half a clock cycle each. In synchronous mode this would be 100 (cycles).
        self.assertAlmostEqual(results(32)["dff"][0], 100 / CLK / 2)

    def test_settings_follow_the_node(self):
        self.assertEqual(ns.configure(32).wireWidth, 56)
        self.assertEqual(ns.configure(7, 350).wireWidth, 20)
        self.assertEqual(ns.configure(7, 350).temp, 350)

    def test_unknown_node_raises(self):
        for call in (lambda: ns.configure(28), lambda: ns.Technology().Configure(
                28, ns.DeviceRoadmap.LSTP, ns.TransistorType.conventional)):
            self.assertRaises(ValueError, call)

    def test_high_performance_below_22nm_raises(self):
        with self.assertRaises(ValueError):
            ns.Technology().Configure(7, ns.DeviceRoadmap.HP, ns.TransistorType.conventional)

    def test_no_uninitialised_memory(self):
        # glibc fills new memory with a pattern when MALLOC_PERTURB_ is set: results must not change.
        def run(pattern):
            env = dict(os.environ, MALLOC_PERTURB_=str(pattern), PYTHONMALLOC="malloc")
            return subprocess.run([sys.executable, __file__, "--print"], env=env, check=True,
                                  stdout=subprocess.PIPE).stdout
        self.assertEqual(len({run(p) for p in (0, 1, 85, 170)}), 1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--print"]:
        print([results(node) for node in NODES])
    else:
        unittest.main()
