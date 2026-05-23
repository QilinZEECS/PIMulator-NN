

from sim.basic.simObj import SimObj

from sim.utils.print import printError
import sim.config as cfg

class LogicObj(SimObj):

    def __init__(self, name):
 
        super(LogicObj, self).__init__(name)
        
        self.dataIn = None
        
        self.dataOut = None
    
    def assignAddress(self,addr):
        
        if cfg.simulationMode == "Function":
        
            if addr < len(self.dataIn):
            
                return {'newAddr':addr, "targetData":self.dataIn}
        
            if addr < len(self.dataIn) + len(self.dataOut):
                        
                return {'newAddr':addr-len(self.dataIn), 'targetData':self.dataOut}
            
        else:
            
            return {'newAddr':0, "targetData":None}
        
        