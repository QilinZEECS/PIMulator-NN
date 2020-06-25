
from sim.memObj import MemObj

from sim.process import process

from sim.port import Port

import numpy as np

from copy import copy

class SRAM(MemObj):
    
    def __init__(self,name,size = 1024):
        
        super(SRAM,self).__init__(name)
                 
        self.size = size
        
    def buildHW(self):
        
        self.data = np.ones([self.size])
        
    @process
    def read(self,event):

        #self.printEvent(event)
 
        action = event.params['action']
        
        if(action == "start"):
            
            #self.printEvent(event)
            
            #event.params['rd'] = copy(self.data)
            
            #print("Successful read Data from",self.name)
            
            self.total_energy += 1e-11
            
            self.addFinishEvent(self.read,4)
            
    @process
    def write(self,event):

        action = event.params['action']
        
        #self.printEvent(event)
        
        if(action == "start"):
            
            #self.data = copy(event.params['rd'])

            self.total_energy += 1e-11
            
            self.addFinishEvent(self.write,4)
            

