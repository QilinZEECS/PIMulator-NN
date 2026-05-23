
from sim.basic.logicObj import LogicObj

from sim.basic.process import process
#from sim.backend.utils import buildSRAM, getSRAMEnergy, getSRAMLatency
import numpy as np

class VPU(LogicObj):
    
    def __init__(self,name = "",size = 32):
        
        super(VPU,self).__init__(name)
                 
        self.size = size
                
    def buildHW(self):
            
        self.dataIn = np.zeros([self.size])
        self.dataOut = np.zeros([self.size])
        
        self.computeEnergyInJ = self.size * 5e-14
        self.computeLatencyIntick = 1
        self.areaInmm2 = self.size * 6e-11
            
    @process    
    def compute(self,event):
        
        action = event.action
                
        if(action == "start"):
            
            #self.printEvent(event)
                        
            #self.dataOut[0:self.size] =  self.dataIn[0:self.size] + self.dataOut[0:self.size]
            
            self.energyInJ += self.computeEnergyInJ
            #print(self.total_energy)
                        
            self.addFinishEvent(latencyIntick = self.computeLatencyIntick)
         


                
