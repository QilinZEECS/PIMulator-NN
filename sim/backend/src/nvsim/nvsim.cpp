

#include <iostream>

#include <boost/python.hpp>
using namespace boost::python;

#include <fstream>
#include <sstream>
#include <iomanip>
#include <math.h>
#include "InputParameter.h"
#include "MemCell.h"
#include "RowDecoder.h"
#include "Precharger.h"
#include "OutputDriver.h"
#include "SenseAmp.h"
#include "Technology.h"
#include "BasicDecoder.h"
#include "PredecodeBlock.h"
#include "SubArray.h"
#include "Mat.h"
#include "BankWithHtree.h"
#include "BankWithoutHtree.h"
#include "Wire.h"
#include "Result.h"
#include "formula.h"
#include "macros.h"

using namespace std;

InputParameter *inputParameter;
Technology *tech;

MemCell *cell;
Wire *localWire;
Wire *globalWire;

void initialize(string memType, int _processNode){
    if (inputParameter) delete inputParameter;
    if (tech) delete tech;
    if (cell) delete cell;

	inputParameter = new InputParameter();
    inputParameter->processNode = _processNode;
	RESTORE_SEARCH_SIZE;

	tech = new Technology();
	tech->Initialize(inputParameter->processNode);

	Technology techHigh;
	double alpha = 0;
	if (inputParameter->processNode > 200){
		// TO-DO: technology node > 200 nm
	} else if (inputParameter->processNode > 120) { // 120 nm < technology node <= 200 nm
		techHigh.Initialize(200);
		alpha = (inputParameter->processNode - 120.0) / 60;
	} else if (inputParameter->processNode > 90) { // 90 nm < technology node <= 120 nm
		techHigh.Initialize(120);
		alpha = (inputParameter->processNode - 90.0) / 30;
	} else if (inputParameter->processNode > 65) { // 65 nm < technology node <= 90 nm
		techHigh.Initialize(90);
		alpha = (inputParameter->processNode - 65.0) / 25;
	} else if (inputParameter->processNode > 45) { // 45 nm < technology node <= 65 nm
		techHigh.Initialize(65);
		alpha = (inputParameter->processNode - 45.0) / 20;
	} else if (inputParameter->processNode >= 32) { // 32 nm < technology node <= 45 nm
		techHigh.Initialize(45);
		alpha = (inputParameter->processNode - 32.0) / 13;
	} else if (inputParameter->processNode >= 22) { // 22 nm < technology node <= 32 nm
		techHigh.Initialize(32);
		alpha = (inputParameter->processNode - 22.0) / 10;
	} else {
		//TO-DO: technology node < 22 nm
	}

	tech->InterpolateWith(techHigh, alpha);

	cell = new MemCell(memType);    
        
    //cell->PrintCell();
	//cout << "area:"<< cell->area <<endl;
}

double readLatency,writeLatency, readDynamicEnergy, writeDynamicEnergy, area;

void calculateResults(int _capacity, int _blockSize){


	int numRowMat, numColumnMat, numActiveMatPerRow, numActiveMatPerColumn;
	int numRowSubarray, numColumnSubarray, numActiveSubarrayPerRow, numActiveSubarrayPerColumn;
	int muxSenseAmp, muxOutputLev1, muxOutputLev2, numRowPerSet;
	int areaOptimizationLevel;							/* actually BufferDesignTarget */
	int localWireType, globalWireType;					/* actually WireType */
	int localWireRepeaterType, globalWireRepeaterType;	/* actually WireRepeaterType */
	int isLocalWireLowSwing, isGlobalWireLowSwing;		/* actually boolean value */

	long long capacity;
	long blockSize;
	int associativity;

	/* for cache data array, memory array */
	Result bestDataResults[(int)full_exploration];	/* full_exploration is always set as the last element in the enum, so if full_exploration is 8, what we want here is a 0-7 array, which is correct */
	Bank *dataBank;
	for (int i = 0; i < (int)full_exploration; i++)
		bestDataResults[i].optimizationTarget = (OptimizationTarget)i;

	localWire = new Wire();
	globalWire = new Wire();

	long long numSolution = 0;

	//inputParameter->PrintInputParameter();

	/* adjust cache data array parameters according to the access mode */
	capacity = (long long)_capacity * 8;
	blockSize = (long) _blockSize;
	associativity = inputParameter->associativity;

	INITIAL_BASIC_WIRE;
	BIGFOR {
		if (blockSize / (numActiveMatPerRow * numActiveMatPerColumn * numActiveSubarrayPerRow * numActiveSubarrayPerColumn) == 0) {
			/* To aggressive partitioning */
			continue;
		}
		CALCULATE(dataBank, data);
		if (!dataBank->invalid) {
			Result tempResult;
			VERIFY_DATA_CAPACITY;
			numSolution++;
			UPDATE_BEST_DATA;
		}
		delete dataBank;
	}

	if (numSolution > 0) {
		Bank * trialBank;
		Result tempResult;
		/* refine local wire type */
		REFINE_LOCAL_WIRE_FORLOOP {
			localWire->Initialize(inputParameter->processNode, (WireType)localWireType,
					(WireRepeaterType)localWireRepeaterType, inputParameter->temperature,
					(bool)isLocalWireLowSwing);
			for (int i = 0; i < (int)full_exploration; i++) {
				LOAD_GLOBAL_WIRE(bestDataResults[i]);
				TRY_AND_UPDATE(bestDataResults[i], data);
			}
		}
		/* refine global wire type */
		REFINE_GLOBAL_WIRE_FORLOOP {
			globalWire->Initialize(inputParameter->processNode, (WireType)globalWireType,
					(WireRepeaterType)globalWireRepeaterType, inputParameter->temperature,
					(bool)isGlobalWireLowSwing);
			for (int i = 0; i < (int)full_exploration; i++) {
				LOAD_LOCAL_WIRE(bestDataResults[i]);
				TRY_AND_UPDATE(bestDataResults[i], data);
			}
		}
	}

	
	if (numSolution <=  0) {
		cout << "[NVSIM]: No valid solutions." << endl;
		exit(-1);
	}

	if (localWire) delete localWire;
	if (globalWire) delete globalWire;

	//cout <<"4" <<endl;
	readLatency = bestDataResults[inputParameter->optimizationTarget].bank->readLatency;
	writeLatency = bestDataResults[inputParameter->optimizationTarget].bank->writeLatency;
	readDynamicEnergy = bestDataResults[inputParameter->optimizationTarget].bank->readDynamicEnergy;	
	writeDynamicEnergy = bestDataResults[inputParameter->optimizationTarget].bank->writeDynamicEnergy;
	area = bestDataResults[inputParameter->optimizationTarget].bank->area;
}


double getReadLatency(){
    return readLatency;
}

double getReadEnergy(){
    return readDynamicEnergy;
}

double getWriteLatency(){
    return writeLatency;
}

double getWriteEnergy(){
    return writeDynamicEnergy;
}

double getArea(){
    return area;
}


BOOST_PYTHON_MODULE(nvsim)
{
    def("initialize",initialize);
    def("calculateResults",calculateResults);
    def("readLatency",getReadLatency);
    def("readEnergy",getReadEnergy);
    def("writeLatency",getWriteLatency); 
    def("writeEnergy",getWriteEnergy); 
    def("area",getArea);              
}
