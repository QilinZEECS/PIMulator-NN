from sim import SimObj
from examples.ISAAC.ima import IMA
from sim import SRAM
from sim import Bus
from sim import process

class Tile(SimObj):
    
    def __init__(self, name):
        super(Tile, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        
    def buildHW(self):
        self.addModule(Bus("Bus-0"))
        # add MAC
        self.addModule(IMA("IMA-0"))      
        self.bind("IMA-0","Bus-0")
        # add SRAM,1024Byte
        self.addModule(SRAM("BUF-0",4096))
        self.bind("BUF-0","Bus-0")
                             
    @process                                   
    def conv(self, event):
                        
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):            
            
            self.addStartEvent(self.subModules["IMA-0"].load, self.conv,{"rs":self.subModules["BUF-0"],"args":"read from BUF-0 to IMA-0.IR-0"})

        if(action == "finish"):
            
            if caller == self.subModules["IMA-0"].load:
               
                self.addStartEvent(self.subModules["IMA-0"].vmm, self.conv,{"args": "to compute vmm."})
        
            if caller == self.subModules["IMA-0"].vmm:
                                
                self.addStartEvent(self.subModules["IMA-0"].save, self.conv,{"rs":self.subModules["BUF-0"],"args":"write from IMA-0.IR-0 to BUF-0"})
            
            if caller == self.subModules["IMA-0"].save:
    
                self.addFinishEvent(self.conv,1)
                       
                    
                

