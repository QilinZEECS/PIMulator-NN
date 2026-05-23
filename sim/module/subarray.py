from sim.basic.logicObj import LogicObj
import numpy as np
from copy import copy
from sim.basic.process import process
from sim.backend.utils import buildSubArray, getSubArrayLatency, getSubArrayEnergy

#from sim.backend.utils import buildSubArrayfromNeuroSIM

class SubArray(LogicObj):
    
    def __init__(self,name= "", row_size = 256, col_size = 256):
        
        super(SubArray,self).__init__(name)
                
        self.row_size = row_size
        self.col_size = col_size
                

    def buildHW(self):

        buildSubArray(self)
                   
    @process
    def compute(self,event):
                       
        action = event.action
                
        if(action == "start"):
                                                
            self.energyInJ += getSubArrayEnergy(self)
            #print(self.total_energy)
                        
            self.addFinishEvent(latencyIntick = getSubArrayLatency(self))
         

