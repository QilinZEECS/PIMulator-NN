from sim.basic.logicObj import LogicObj
import numpy as np

from sim.basic.process import process

class ReLU(LogicObj):
    
    def __init__(self,name="",size = 256):
        
        super(ReLU,self).__init__(name)
                
        self.size = 256
                

    def buildHW(self):

        self.dataIn = np.ones([256])
        self.dataOut = np.ones([256])
        
        self.areaInm2 = 1e-8
        self.readEnergyInJ = 1e-11
        self.writeEnergyInJ = 1e-11
        self.computeEnergyInJ = 1e-10
        self.readLatencyIntick = 1
        self.writeLatencyIntick = 1        
        self.computeLatencyIntick = 5
           
        
    @process
    def compute(self,event):
                       
        action = event.action
                
        if(action == "start"):
            
            #print(self.dataIn)
                        
            self.dataOut =  self.dataIn*(self.dataIn>0)
            
            self.energyInJ += self.computeEnergyInJ
            #print(self.total_energy)
                        
            self.addFinishEvent(latencyIntick = self.computeLatencyIntick)
         

