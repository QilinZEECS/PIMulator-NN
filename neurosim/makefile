# default PTRHON_VERSION is 3.6 on Mac, 3.5 in other os
# if you installed other python version, Please specific your Python Version below
PYTHON_VERSION = 3.6
TARGET = neurosim

DEPENDCY = neurosim.o Param.o Technology.o MemCell.o SubArray.o FunctionUnit.o formula.o Adder.o RowDecoder.o MultilevelSAEncoder.o Mux.o WLDecoderOutput.o DFF.o DeMux.o Precharger.o SenseAmp.o DecoderDriver.o SRAMWriteDriver.o ReadCircuit.o SwitchMatrix.o ShiftAdd.o WLNewDecoderDriver.o NewSwitchMatrix.o CurrentSenseAmp.o MultilevelSenseAmp.o Buffer.o

CFLAGS = -lm -pthread -O3 -std=c++11 -march=native -Wall -funroll-loops -Wno-unused-result -w
osname := $(shell uname)

# Only need to change if you install boost-python from source
BOOST_INC = /usr/local/include/boost
BOOST_LIB = /usr/local/lib

# $(info $$osname is [${osname}])

# if PYTHON_VERSION not set, set default PYTHON_VERSION
EXPORT_DYNAMIC_NAME = export_dynamic


$(eval REMAINDER := $$$(PYTHON_VERSION))
FIRST := $(subst $(REMAINDER),,$(PYTHON_VERSION))

# set default PYTHON_INCLUDE and LIBPYTHON_PATH for different os
# PYTHON_INCLUDE should be the path contain pyconfig.h
# LIBPYTHON_PATH should be the path contain libpython3.6 or libpython3.5 or libpython2.7 or whichever your python version
	PYTHON_INCLUDE = /usr/include/python$(PYTHON_VERSION)
	LIBPYTHON_PATH = /usr/lib/python$(PYTHON_VERSION)/config

# boost python lib, on mac, default is lboost_python for python2.x, lboost_python3 for python3.x
# on ubuntu, name ===> python3.5m
# on mac, name ===> python3.6
ifeq ($(FIRST), 3)
	BOOST = lboost_python3
	ifeq ($(osname), Darwin)
		PYTHON_VERSION_FINAL = $(PYTHON_VERSION)
	else
		PYTHON_VERSION_FINAL = $(PYTHON_VERSION)m
	endif
else
	BOOST = lboost_python
	PYTHON_VERSION_FINAL = $(PYTHON_VERSION)
endif

 
neurosim.so: $(DEPENDCY)
	g++ $(CFLAGS) -shared -Wl,-$(EXPORT_DYNAMIC_NAME) $(DEPENDCY) -L$(BOOST_LIB) -$(BOOST) -L$(LIBPYTHON_PATH) -lpython$(PYTHON_VERSION_FINAL) -o neurosim.so
 
neurosim.o: neurosim.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c neurosim.cpp
	
Param.o: Param.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c Param.cpp

Technology.o: Technology.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c Technology.cpp

MemCell.o: MemCell.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c MemCell.cpp

SubArray.o: SubArray.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c SubArray.cpp
	
FunctionUnit.o: FunctionUnit.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c FunctionUnit.cpp
	
formula.o: formula.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c formula.cpp

Adder.o: Adder.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c Adder.cpp
	
RowDecoder.o: RowDecoder.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c RowDecoder.cpp
	
Mux.o: Mux.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c Mux.cpp
	
WLDecoderOutput.o: WLDecoderOutput.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c WLDecoderOutput.cpp
	
DFF.o: DFF.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c DFF.cpp
	
DeMux.o: DeMux.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c DeMux.cpp
	
Precharger.o: Precharger.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c Precharger.cpp

SenseAmp.o: SenseAmp.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c SenseAmp.cpp
	
DecoderDriver.o: DecoderDriver.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c DecoderDriver.cpp
	
SRAMWriteDriver.o: SRAMWriteDriver.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c SRAMWriteDriver.cpp
	
ReadCircuit.o: ReadCircuit.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c ReadCircuit.cpp
	
SwitchMatrix.o: SwitchMatrix.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c SwitchMatrix.cpp
	
ShiftAdd.o: ShiftAdd.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c ShiftAdd.cpp
	
WLNewDecoderDriver.o: WLNewDecoderDriver.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c WLNewDecoderDriver.cpp
	
NewSwitchMatrix.o: NewSwitchMatrix.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c NewSwitchMatrix.cpp
	
CurrentSenseAmp.o: CurrentSenseAmp.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c CurrentSenseAmp.cpp

MultilevelSenseAmp.o: MultilevelSenseAmp.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c MultilevelSenseAmp.cpp
	
MultilevelSAEncoder.o: MultilevelSAEncoder.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c MultilevelSAEncoder.cpp
	
Buffer.o: Buffer.cpp
	g++ $(CFLAGS) -I$(PYTHON_INCLUDE) -I$(BOOST_INC) -fPIC -c Buffer.cpp
	