
from sim.basic.memObj import MemObj

from sim.basic.process import process
#from sim.backend.utils import buildSRAM, getSRAMEnergy, getSRAMLatency
import numpy as np

class DRAMBank(MemObj):
    
    def __init__(self,name = "",sizeInbyte = 1024*32,wordWidth = 128*8):
        
        super(DRAMBank,self).__init__(name)
                 
        self.sizeInbyte = sizeInbyte
        
        self.wordWidth = wordWidth
                
    def buildHW(self):
            
        self.dataMem = np.ones([self.sizeInbyte])
        
            
    @process
    def io(self,event):
        
         
        action = event.action
        #lenth = event.params["src"]['lenth']
        
        if(action == "start"):
            
            #self.printEvent(event)
            
            self.processIOFunction(event)
            
            if event.params['op'] == "load":

                #self.processReadFunction(event)
                  
                self.addFinishEvent(5)
            
            
            if event.params['op'] == 'save':
                
                #self.processWriteFunction(event)            
            
                #self.energyInJ += getSRAMEnergy(self,lenth,'write')
            
                self.addFinishEvent(10)
                
