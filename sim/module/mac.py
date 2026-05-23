from sim.basic.logicObj import LogicObj
import numpy as np

from .process import process

class MAC(LogicObj):
    
    def __init__(self,name= ""):
        
        super(MAC,self).__init__(name)
        
    def buildHW(self):

        self.dataIn = np.ones([8])
        self.dataOut = np.ones([1])
                   
    @process
    def compute(self,event):
                       
        action = event.action
                
        if(action == "start"):
            
            #print(self.dataIn)
                        
            #self.dataOut= copy(np.dot(self.dataMem,self.dataIn))
            
            self.energyInJ += 1
            #print(self.total_energy)
                        
            self.addFinishEvent(latencyIntick = 1)
         

