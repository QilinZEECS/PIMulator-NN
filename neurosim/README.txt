1.typedef: The head file for several definations, include technologynode blabla

2.functionunit: basic module of a circuit unit, define the latency, area, power blabla. "all circuit module would inherent this functionunit."
--2.1.construction(InputParameter& _inputParameter, Technology& _tech, MemCell& _cell) transistor and memory parameters
--2.2.PrintProperty(): print area, energy, latency results

3.formula: some formula to compute transistor parameter, capacity, resistance blabla


4.subArray: This is a grouped module for a XB array including peripherals, inherent from FunctionUnit
--4.1.initialize(int _numRow, int _numCol, double _unitWireRes), array related params, p.s. DNN_NeuroSim does not support accuracy verification! in this function, no double 2-D array is build, the array is virtual!
--4.2. use conventionalSequential, conventionalParallel, and blabla to config inner-Macro Pipeline, p.s. No code for assignment in this module! Coding style is shit! It should be called in the top.
--4.3.CalculateLatency(const vector<int> colRes): it seems that CalculateLatency is dependent to input.
--4.4. 130nm, 128x128 readLatency 54.ns, 1bit


5.Param: This is params for simulation settings, instantiated in "Defination.h".

6.ProcessingUnit: initialize subarray
--6.1.ProcessingUnitInitialize(SubArray *& subArray, InputParameter& inputParameter, Technology& tech, MemCell& cell, int _numSubArrayRow, int _numSubArrayCol)  initialize all param, including tech

7.Tile: Group of PU
--7.1 TileInitialize(InputParameter& inputParameter, Technology& tech, MemCell& cell, double _numPE, double _peSize), define and INITIALIZE modules in PU, called ProcessingUnitInitialize and Bus->initialize, blabla

8.Chip: Group of Chip
--8.1 ChipDesignInitialize(): P.s. DEFINE MODULES, NOT INITIALIZED! also, config the neural networks
--8.2 ChipInitialize(): initialize modules in chip, called tileinitialize and bus initialize blabla. Why two functions? Fuck

9.main:
execution flow:
--load hardware Parameters
--load networkConfig from csv
--ChipDesignInitialze, how many PEs blabla
--Mapping the DNN, according to the networkConfig and how many PEs, P.S. in this step, everything is not initialized, so NO area information
--Print the FloorPlan
--Calculating how many iterations should be performed according to the model
--ChipInitialize -> TileInitialize->PUInitialize, Notice, the input param is initialized in PUInitialize function
--Calculate Area
--for each layer, calculate power and energy
FUCKING EXECUTION FLOW

Desired execution flow:
--build hardware
----load hardware Parameters and initialize
----ChipInitialize -> TileInitialize -> PUInitialize
----Calculate Area(optional)
--build software
----load networkConfig from csv
----Mapping the DNN, according to the networkConfig and how many PEs, P.S. in this step, everything is not initialized, so NO area information
----Calculating how many iterations should be performed according to the model
--simulate
----for each layer, calculate power and energy
That's CLEAR!

10. InputParam and Param should be merged.

11. Several variables should be initialized in the class. Other wise it would induce some unpredictable errors.
--SubArray.h:	double activityRowWrite=0;	// Activity for # of rows in the write
--SubArray.h:	double activityColWrite=0;	// Activity for # of columns in the write 
--SubArray.h:	double activityRowRead=0;		// Activity for # of rows in the read 
--SubArray.h:	bool FPGA = 0; 
--NewSwitchMatrix.h:	double resTg = 1e-20; 
--NewSwitchMatrix.h:	double rampInput = 1e20, rampOutput = 1e20; 
--Mux.h:	bool FPGA=0; 
