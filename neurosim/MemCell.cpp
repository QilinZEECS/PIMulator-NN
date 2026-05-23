/*******************************************************************************
* Copyright (c) 2015-2017
* School of Electrical, Computer and Energy Engineering, Arizona State University
* PI: Prof. Shimeng Yu
* All rights reserved.
* 
* This source code is part of NeuroSim - a device-circuit-algorithm framework to benchmark 
* neuro-inspired architectures with synaptic devices(e.g., SRAM and emerging non-volatile memory). 
* Copyright of the model is maintained by the developers, and the model is distributed under 
* the terms of the Creative Commons Attribution-NonCommercial 4.0 International Public License 
* http://creativecommons.org/licenses/by-nc/4.0/legalcode.
* The source code is free and you can redistribute and/or modify it
* by providing that the following conditions are met:
* 
*  1) Redistributions of source code must retain the above copyright notice,
*     this list of conditions and the following disclaimer.
* 
*  2) Redistributions in binary form must reproduce the above copyright notice,
*     this list of conditions and the following disclaimer in the documentation
*     and/or other materials provided with the distribution.
* 
* THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
* ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
* WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
* DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
* FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
* DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
* SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
* CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
* OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
* OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
* 
* Developer list: 
*   Pai-Yu Chen	    Email: pchen72 at asu dot edu 
*                    
*   Xiaochen Peng   Email: xpeng15 at asu dot edu
********************************************************************************/


#include "MemCell.h"

void MemCell::Initialize(Param& inputParameter){

    memCellType = inputParameter.memcelltype;
    accessType  = inputParameter.accesstype;

	resistanceOn = inputParameter.resistanceOn;	                                // Ron resistance at Vr in the reported measurement data (need to recalculate below if considering the nonlinearity)
	resistanceOff = inputParameter.resistanceOff;	                                // Roff resistance at Vr in the reported measurement dat (need to recalculate below if considering the nonlinearity)
	resistanceAvg = (resistanceOn + resistanceOff)/2;            // Average resistance (for energy estimation)
	readVoltage = inputParameter.readVoltage;	                                    // On-chip read voltage for memory cell
	readPulseWidth = inputParameter.readPulseWidth;
	accessVoltage = inputParameter.accessVoltage;                                       // Gate voltage for the transistor in 1T1R
	resistanceAccess = inputParameter.resistanceAccess;
	featureSize = inputParameter.featuresize; 

	if (memCellType == Type::SRAM) {   // SRAM
		heightInFeatureSize = inputParameter.heightInFeatureSizeSRAM;                   // Cell height in feature size
		widthInFeatureSize = inputParameter.widthInFeatureSizeSRAM;                     // Cell width in feature size
		widthSRAMCellNMOS = inputParameter.widthSRAMCellNMOS;
		widthSRAMCellPMOS = inputParameter.widthSRAMCellPMOS;
		widthAccessCMOS = inputParameter.widthAccessCMOS;
		minSenseVoltage = inputParameter.minSenseVoltage;
	} else {
		heightInFeatureSize = (accessType==CMOS_access)? inputParameter.heightInFeatureSize1T1R : inputParameter.heightInFeatureSizeCrossbar;         // Cell height in feature size
		widthInFeatureSize = (accessType==CMOS_access)? inputParameter.widthInFeatureSize1T1R : inputParameter.widthInFeatureSizeCrossbar;            // Cell width in feature size
	}


}