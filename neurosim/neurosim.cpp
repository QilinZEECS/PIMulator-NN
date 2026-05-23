#include <iostream>
#include <boost/python.hpp>

using namespace std;
using namespace boost::python;

#include "constant.h"
#include "formula.h"
#include "Param.h"
#include "MemCell.h"
#include "SubArray.h"
#include "Buffer.h"
#include "DFF.h"
#include "Technology.h"
#include <string>


BOOST_PYTHON_MODULE(neurosim)
{
    class_<Param>("Param",init<string,string,double,double,double>())
        //.def("init", &Param::initialize)
    ;
    class_<Technology>("Tech")
        .def_readonly("init", &Technology::initialized)
        .def("report",&Technology::PrintProperty)
        .def("initialize", &Technology::Initialize)
    ;
    class_<MemCell>("MemCell")
        .def("initialize", &MemCell::Initialize)
    ;
    class_<SubArray>("SubArray",init<Param&, Technology&, MemCell&>())
        .def("initialize", &SubArray::Initialize)
        .def_readonly("area", &SubArray::area)
        .def_readonly("latency", &SubArray::readLatency)
        .def_readonly("energy", &SubArray::readDynamicEnergy)
        .def("calculateArea",&SubArray::CalculateArea)
        .def("calculateLatency",&SubArray::CalculateLatency)
        .def("calculateEnergy",&SubArray::CalculatePower)
        .def("report",&SubArray::PrintProperty)
    ;
    class_<Buffer>("SRAM",init<Param&, Technology&, MemCell&>())
        .def("initialize", &Buffer::Initialize)
        .def_readonly("area", &Buffer::area)
        .def_readonly("readLatency", &Buffer::readLatency)
        .def_readonly("readEnergy", &Buffer::readDynamicEnergy)
        .def_readonly("writeLatency", &Buffer::writeLatency)
        .def_readonly("writeEnergy", &Buffer::writeDynamicEnergy)
        .def("calculateArea",&Buffer::CalculateArea)
        .def("calculateLatency",&Buffer::CalculateLatency)
        .def("calculateEnergy",&Buffer::CalculatePower)
    ;
    //class_<FunctionUnit>("FunctionUnit");
}

