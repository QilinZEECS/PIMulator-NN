
from sim.basic.memObj import MemObj

from sim.basic.process import process
from sim.backend.utils import buildSRAM, getSRAMEnergy, getSRAMLatency

class FIFO(MemObj):
    
    def __init__(self,name = "",sizeInbyte = 1024,wordWidth = 128):
        
        super(FIFO,self).__init__(name)
        
        self.readPointer = 0
        
        self.writePointer = 0
                 
        self.sizeInbyte = sizeInbyte
        
        self.wordWidth = wordWidth
                
    def buildHW(self):
        
        pass
            
        
            
    @process
    def io(self,event):
    
        action = event.action
        lenth = event.params["src"]['lenth']
        
        if(action == "start"):
                        
            self.processIOFunction(event)
            
            if event.params['op'] == "load":
                
                self.readPointer += 1
                                    
                self.addFinishEvent(getSRAMLatency(self,lenth,'read'))
                
                return 
            
            if event.params['op'] == 'save':    
                
                self.writePointer += 1
                
                self.energyInJ += getSRAMEnergy(self,lenth,'write')
            
                self.addFinishEvent(getSRAMLatency(self,lenth,'write'))
                                            
                
                return
            
