

from sim.basic.simObj import SimObj

from .process import process
from sim.utils.print import printError
import sim.config as cfg

class MemObj(SimObj):

    def __init__(self, name):
 
        super(MemObj, self).__init__(name)
        
        self.dataMem = None
        
    def assignAddress(self,addr):
        
        return {'newAddr':addr, "targetData":self.dataMem}
        
