from sim.simObj import SimObj
import numpy as np
from sim.process import process
from sim.port import Port
class XB(SimObj):
    
    def __init__(self,name, row_size = 256, col_size = 256):
        
        super(XB,self).__init__(name)
                
        self.row_size = row_size
        self.col_size = col_size

    def buildHW(self):
                
        self.inputReg = np.zeros([self.row_size])
        self.outputReg = np.zeros([self.col_size])
        
        self.mem = np.zeros([self.row_size,self.col_size])
        
        
    @process
    def compute(self,event):
                       
        action = event.params['action']
                
        if(action == "start"):

            #self.printEvent(event)
            
            self.total_energy += 1e-11
            
            self.addFinishEvent(self.compute,latency = 1000)
         

