// Python binding for the NeuroSim classes used by LightSim.
// Kept apart from the official code so that NeuroSim updates do not touch it.
#include <pybind11/pybind11.h>
#include <set>
#include <stdexcept>
#include <string>

#include "../Adder.h"
#include "../AdderTree.h"
#include "../BitShifter.h"
#include "../Buffer.h"
#include "../Bus.h"
#include "../DFF.h"
#include "../HTree.h"
#include "../Param.h"
#include "../Technology.h"
#include "../typedef.h"

namespace py = pybind11;

// Global settings read by all NeuroSim classes. The standalone program defines it in Definition.h instead.
Param *param = new Param();

// NeuroSim calls exit() for an unknown node, which would end the Python process without a message.
static void checkNode(int technode) {
    static const std::set<int> nodes = {130, 90, 65, 45, 32, 22, 14, 10, 7, 5, 3, 2, 1};
    if (!nodes.count(technode))
        throw std::invalid_argument("NeuroSim does not support technology node " + std::to_string(technode) + " nm");
}

// Methods and results shared by all circuit modules.
template <class T>
static py::class_<T> module_(py::module_ &m, const char *name) {
    return py::class_<T>(m, name)
        // The C++ objects keep references to these arguments, so keep them alive as well.
        .def(py::init<InputParameter &, Technology &, MemCell &>(),
             py::keep_alive<1, 2>(), py::keep_alive<1, 3>(), py::keep_alive<1, 4>())
        .def("Configure", &T::Initialize)
        .def("CalculateArea", &T::CalculateArea)
        .def("CalculateLatency", &T::CalculateLatency)
        .def("CalculatePower", &T::CalculatePower)
        .def_readonly("area", &T::area)
        .def_readonly("width", &T::width)
        .def_readonly("height", &T::height)
        .def_readonly("readLatency", &T::readLatency)
        .def_readonly("writeLatency", &T::writeLatency)
        .def_readonly("readDynamicEnergy", &T::readDynamicEnergy)
        .def_readonly("writeDynamicEnergy", &T::writeDynamicEnergy);
}

PYBIND11_MODULE(neurosim, m) {
    m.attr("NEUROSIM_VERSION") = "1.5";

    py::enum_<DeviceRoadmap>(m, "DeviceRoadmap")
        .value("HP", DeviceRoadmap::HP)
        .value("LSTP", DeviceRoadmap::LSTP);
    py::enum_<TransistorType>(m, "TransistorType")
        .value("conventional", TransistorType::conventional)
        .value("FET_2D", TransistorType::FET_2D)
        .value("TFET", TransistorType::TFET);
    py::enum_<BusMode>(m, "BusMode")
        .value("HORIZONTAL", BusMode::HORIZONTAL)
        .value("VERTICAL", BusMode::VERTICAL);
    py::enum_<AreaModify>(m, "AreaModify")
        .value("NONE", AreaModify::NONE)
        .value("MAGIC", AreaModify::MAGIC)
        .value("OVERRIDE", AreaModify::OVERRIDE);

    py::class_<Param>(m, "Param")
        .def_readonly("technode", &Param::technode)
        .def_readonly("temp", &Param::temp)
        .def_readwrite("synchronous", &Param::synchronous)
        .def_readwrite("wireWidth", &Param::wireWidth)
        .def_readwrite("unitLengthWireResistance", &Param::unitLengthWireResistance)
        .def_readwrite("inputtoggle", &Param::inputtoggle)
        .def_readwrite("outputtoggle", &Param::outputtoggle)
        .def_readonly("widthAccessCMOS", &Param::widthAccessCMOS)
        .def_readonly("widthSRAMCellNMOS", &Param::widthSRAMCellNMOS)
        .def_readonly("widthSRAMCellPMOS", &Param::widthSRAMCellPMOS)
        .def_readonly("minSenseVoltage", &Param::minSenseVoltage);

    m.def("configure", [](int technode, int temperature) {
            checkNode(technode);
            *param = Param(technode, temperature);
            param->synchronous = false;  // return latencies in seconds, not clock cycles
            return param;
        }, py::arg("technode"), py::arg("temperature") = 300, py::return_value_policy::reference,
        "Reset the global NeuroSim settings for a technology node (nm) and temperature (K). "
        "Call this before creating any module.");

    py::class_<InputParameter>(m, "InputParameter")
        .def(py::init<>())
        .def_readwrite("temperature", &InputParameter::temperature)
        .def_readwrite("transistorType", &InputParameter::transistorType)
        .def_readwrite("deviceRoadmap", &InputParameter::deviceRoadmap)
        .def_readwrite("processNode", &InputParameter::processNode);

    py::class_<Technology>(m, "Technology")
        .def(py::init<>())
        .def("Configure", [](Technology &t, int technode, DeviceRoadmap roadmap, TransistorType type) {
            checkNode(technode);
            if (technode <= 14 && roadmap == DeviceRoadmap::HP)
                throw std::invalid_argument("NeuroSim supports only DeviceRoadmap.LSTP at 14 nm and below");
            t.Initialize(technode, roadmap, type);
        })
        .def_readonly("featureSize", &Technology::featureSize)
        .def_readonly("vdd", &Technology::vdd);

    py::class_<MemCell>(m, "MemCell")
        .def(py::init<>())
        .def_readwrite("widthAccessCMOS", &MemCell::widthAccessCMOS)
        .def_readwrite("widthSRAMCellNMOS", &MemCell::widthSRAMCellNMOS)
        .def_readwrite("widthSRAMCellPMOS", &MemCell::widthSRAMCellPMOS)
        .def_readwrite("minSenseVoltage", &MemCell::minSenseVoltage);

    module_<Adder>(m, "Adder").def_readonly("numAdder", &Adder::numAdder);
    module_<AdderTree>(m, "AdderTree").def_readonly("numAdderTree", &AdderTree::numAdderTree);
    module_<BitShifter>(m, "BitShifter").def_readonly("numUnit", &BitShifter::numUnit);
    module_<Buffer>(m, "Buffer").def_readonly("interface_width", &Buffer::interface_width);
    module_<Bus>(m, "Bus").def_readonly("busWidth", &Bus::busWidth);
    module_<DFF>(m, "DFF").def_readonly("numDff", &DFF::numDff);
    module_<HTree>(m, "HTree").def_readonly("busWidth", &HTree::busWidth);
}
