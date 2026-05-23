
import sim.config as cfg

import numpy as np
import math
from sim.utils.print import printError,printLogo

_ns = None
_nvsim = None
_param = None
_tech = None
_memCell = None

def _load_neurosim():
    global _ns, _param, _tech, _memCell
    if _ns is None:
        from sim.backend.neurosim import param, tech, memCell
        import sim.backend.lib.neurosim as ns
        _ns = ns
        _param = param
        _tech = tech
        _memCell = memCell

def _load_nvsim():
    global _nvsim
    if _nvsim is None:
        import sim.backend.lib.nvsim as nvsim
        _nvsim = nvsim

subarrayBackendList = ["NeuroSIM","Virtual"]

sramBackendList = ["NeuroSIM","NVSIM","Virtual"]


def readSRAMDataFromFile():
    
    import os
    
    filepath = os.getcwd() +"/sim/backend/sram.dat"
    
    file = open(filepath,"r")
    
    sramResults = {}
    
    for item in file:
        
        sramResults.update({item.split(" ")[0]:[float(item.split(" ")[1]),int(item.split(" ")[2]),int(item.split(" ")[3]),float(item.split(" ")[4]),float(item.split(" ")[5])]})
    
    file.close()
    
    return sramResults
    
    


def buildSubArray(subarray):
    
    if cfg.simulationMode == "Function":
    
        subarray.dataIn = np.zeros([subarray.row_size])
    
        subarray.dataOut = np.zeros([subarray.col_size])
    
        subarray.dataMem = np.random.randint(5,size = (subarray.row_size,subarray.col_size))
    
    if(cfg.subarray_backend == "NeuroSIM"):

        #printLogo("Building Subarray "+ subarray.name + ", backend: NeuroSIM.")
        
        buildSubArrayfromNeuroSIM(subarray)
        
    elif(cfg.subarray_backend == "Virtual"):
        
        buildSubArrayVirtual(subarray)        
        
    else:

        print("--Current supported backend list:")
        for item in subarrayBackendList:
            print("----"+item)           
        printError("Cannot use "+ cfg.subarray_backend +"as a SubArray simulation backend. Check 'subarray_backend' in './sim/config.py'.")
        
def getSubArrayLatency(subarray):
    
    if(cfg.subarray_backend == "NeuroSIM"):

        subarray.circuit.calculateLatency()
       
        return math.ceil(subarray.circuit.latency/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)
    
    if(cfg.subarray_backend == "Virtual"):
        
        return math.ceil(5e-8/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)

def getSubArrayEnergy(subarray):
    
    if(cfg.subarray_backend == "NeuroSIM"):
    
        subarray.circuit.calculateEnergy()
    
        return subarray.circuit.energy

    if(cfg.subarray_backend == "Virtual"):
        
        return 3e-11


def buildSubArrayfromNeuroSIM(subarray):
    _load_neurosim()
    subarray.circuit = _ns.SubArray(_param, _tech, _memCell)
    subarray.circuit.initialize(subarray.row_size, subarray.col_size)
    subarray.circuit.calculateArea()
    subarray.circuit.calculateLatency()
    subarray.circuit.calculateEnergy()
    subarray.areaInm2 = subarray.circuit.area

    if cfg.backend_report:
        subarray.circuit.report()
    #subarray.circuit.calculateLatency()
    
def buildSubArrayVirtual(subarray):
    
    subarray.areaInm2 = 0

sramResults = readSRAMDataFromFile()

def buildSRAM(sram):
    
    if cfg.simulationMode == "Function":
        
        sram.dataMem = np.ones([sram.sizeInbyte])

    #printLogo("Building SRAM "+ sram.name + ", backend: " +cfg.sram_backend +". ")
        
    if(cfg.sram_backend == "Virtual"):
        
        buildSRAMVirtual(sram)        

    elif(cfg.sram_backend == "NeuroSIM"):
        
        buildSRAMfromNeuroSIM(sram)   
        
    elif(cfg.sram_backend == "NVSIM"):

        sram_cfg = str(sram.sizeInbyte) +"_" + str(sram.wordWidth)
    
        if sram_cfg in sramResults.keys():
        
            buildSRAMFromList(sram)
        
        else:
            
            buildSRAMfromNVSIM(sram)   
        
    else:

        print("--Current supported backend list:")
        
        for item in sramBackendList:

            print("----"+item)          
        printError("Cannot use "+ cfg.sram_backend +" as a SRAM simulation backend. Check 'subarray_backend' in './sim/config.py'.")


def buildSRAMFromList(sram):

    sram_cfg = str(sram.sizeInbyte) +"_" + str(sram.wordWidth)
        
    sram.areaInm2 = sramResults[sram_cfg][0]

    sram.readLatencyIntick = sramResults[sram_cfg][1]
    sram.writeLatencyIntick = sramResults[sram_cfg][2]
    sram.readEnergyInJ = sramResults[sram_cfg][3]
    sram.writeEnergyInJ = sramResults[sram_cfg][4]   
    

def buildSRAMfromNeuroSIM(sram):
    _load_neurosim()
    sram.circuit = _ns.SRAM(_param, _tech, _memCell)
    sram.circuit.initialize(sram.sizeInbyte*8, sram.wordWidth,1)
    sram.circuit.calculateArea()
    sram.circuit.calculateLatency(8)
    sram.circuit.calculateEnergy(8)    
    sram.areaInm2 = sram.circuit.area
    
    
    if cfg.backend_report:
        sram.circuit.report()

def buildSRAMfromNVSIM(sram):
    _load_nvsim()
    _nvsim.initialize("SRAM", cfg.processNode)
    _nvsim.calculateResults(sram.sizeInbyte, sram.wordWidth)

    sram.areaInm2 = _nvsim.area()
    sram.readLatencyIntick = math.ceil(_nvsim.readLatency()/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)
    sram.writeLatencyIntick = math.ceil(_nvsim.writeLatency()/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)
    sram.readEnergyInJ = _nvsim.readEnergy()
    sram.writeEnergyInJ = _nvsim.writeEnergy()

    sram_cfg = str(sram.sizeInbyte) +"_" + str(sram.wordWidth)
    
    sramResults.update({sram_cfg:[sram.areaInm2,sram.readLatencyIntick,sram.writeLatencyIntick,sram.readEnergyInJ,sram.writeEnergyInJ]})
 
    import os
    
    filepath = os.getcwd() +"/sim/backend/sram.dat"
        
    file = open(filepath,"a")
    
    data = sram_cfg +" " + str(sram.areaInm2) + " " + str(sram.readLatencyIntick) + " " + str(sram.writeLatencyIntick) + " " + str(sram.readEnergyInJ) + " " + str(sram.writeEnergyInJ) + "\n"
    
    file.write(data)
    
    file.close()

def getSRAMLatency(sram, dataSizeInByte = 1, op = "read"):
    
    if(cfg.sram_backend == "NeuroSIM"):
    
        sram.circuit.calculateLatency(dataSizeInByte*8)
    
        if op == "read":
            
            print(sram.circuit.readLatency)   
            
            return math.ceil(sram.circuit.readLatency/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)
    
        if op == "write":
        
            return math.ceil(sram.circuit.writeLatency/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)   
        
    else:
        
        if op == "read":
                    
        
            return math.ceil(dataSizeInByte*8/sram.wordWidth)*sram.readLatencyIntick
    
        if op == "write":
                    
            return math.ceil(dataSizeInByte*8/sram.wordWidth)*sram.writeLatencyIntick         



def getSRAMEnergy(sram, dataSizeInByte = 1, op = "read"):

    if(cfg.sram_backend == "NeuroSIM"):
    
        sram.circuit.calculateEnergy(dataSizeInByte*8)
    
        if op == "read":
            
            return sram.circuit.readEnergy
        
        if op == "write":
            
            return sram.circuit.writeEnergy
        
    else:
        
        if op == "read":
        
            return (dataSizeInByte*8/sram.wordWidth)*sram.readEnergyInJ
    
        if op == "write":
        
            return (dataSizeInByte*8/sram.wordWidth)*sram.writeEnergyInJ         
        

def buildSRAMVirtual(sram):
    
    sram.areaInm2 = 2e-9
    sram.readLatencyIntick = math.ceil(1e-9/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)
    sram.writeLatencyIntick = math.ceil(1e-9/cfg.clkCycle)*int(cfg.clkCycle/cfg.timeStep)
    sram.readEnergyInJ = 1e-11
    sram.writeEnergyInJ = 1e-11  
    
    

    
    
