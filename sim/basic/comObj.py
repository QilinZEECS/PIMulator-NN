

from sim.basic.simObj import SimObj

from .process import process
from sim.utils.print import printError
import sim.config as cfg

class ComObj(SimObj):

    def __init__(self, name):
 
        super(ComObj, self).__init__(name)
        
            
            
    def processReadFunction(self,event):
                
        src = event.params["src"]

        dst = event.params["dst"]
                
        if cfg.simulationMode is "Function": 
                    
            data = self.data[src['addr0']: src['addr1']+1]
            
            if(len(data) > len(dst['targetData'])):
                
                printError("Trying to load a vector from "+src['module'].name +" to " +dst['module'].name +". The length of the vector is greater than destination register.")
            
            dst['targetData'][0:len(data)] = data

        
    def processWriteFunction(self,event):
        
        src = event.params["src"]

        dst = event.params["dst"]

        if cfg.simulationMode is "Function":
            
            data = dst["targetData"]
   
            self.data[src['addr0']: src['addr1']+1] = data
            
            #print(self.data)
            