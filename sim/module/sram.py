
from sim.basic.memObj import MemObj

from sim.basic.process import process
from sim.backend.utils import buildSRAM, getSRAMEnergy, getSRAMLatency

class SRAM(MemObj):
    
    def __init__(self,name = "",sizeInbyte = 1024,wordWidth = 128):
        
        super(SRAM,self).__init__(name)
                 
        self.sizeInbyte = sizeInbyte
        
        self.wordWidth = wordWidth
                
    def buildHW(self):
            
        buildSRAM(self)
                
            
    @process
    def io(self,event):
    
        #print(id(self.eventInProgress['io'].caller))
        #self.printEvent(event) 
        action = event.action
        lenth = event.params["src"]['lenth']
        
        if(action == "start"):
            
            #self.printEvent(event)
            
            self.processIOFunction(event)
            
            if event.params['op'] == "load":
            
                self.energyInJ += getSRAMEnergy(self,lenth,'read')
                        
                self.addFinishEvent(getSRAMLatency(self,lenth,'read'))
                
                return 
            
            if event.params['op'] == 'save':    
                
                #print(getSRAMLatency(self,lenth,'write'))
                        
                self.energyInJ += getSRAMEnergy(self,lenth,'write')
            
                self.addFinishEvent(getSRAMLatency(self,lenth,'write'))
                                            
                
                return
            
