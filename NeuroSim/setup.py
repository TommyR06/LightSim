# Builds the `neurosim` Python module (binding in python/neurosim.cpp).
# Install from the repo root with:  pip install --no-build-isolation ./NeuroSim
from pybind11.setup_helpers import Pybind11Extension, ParallelCompile
from setuptools import setup

ParallelCompile("NPY_NUM_BUILD_JOBS", default=4).install()

# Only the classes exposed to Python and what they depend on.
SOURCES = [
    "python/neurosim.cpp",
    "Adder.cpp", "AdderTree.cpp", "BitShifter.cpp", "Buffer.cpp", "Bus.cpp", "DFF.cpp", "FunctionUnit.cpp",
    "HTree.cpp", "Param.cpp", "Precharger.cpp", "RowDecoder.cpp", "SRAMWriteDriver.cpp", "SenseAmp.cpp",
    "Technology.cpp", "formula.cpp",
]

setup(
    name="neurosim",
    version="1.5",
    description="Python binding for NeuroSim V1.5, for LightSim",
    ext_modules=[
        Pybind11Extension(
            "neurosim", SOURCES, cxx_std=11,
            extra_compile_args=["-O3", "-w"],
            extra_link_args=["-Wl,-z,now"],  # fail on import if a source is missing
        ),
    ],
    py_modules=[],
)
