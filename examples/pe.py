from sim import SimObj
from sim import MAC
from sim import SRAM

class PE(SimObj):
    
    def __init__(self, name):
        super(PE, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        self.readBytes = 0
        
    def buildHW(self):
        # add MAC
        self.addModule(MAC("MAC-0"))             
        # add SRAM,1024Byte
        self.addModule(SRAM("SRAM-0",1024))
        
    def process(self, event):
        """
        * The data of the PE
        Args:
            action in ["startconv", "startread", "startwrite", "startcompute", "finishconv","finishread","finishwrite","finishcompute"]
        """
        action = event.params['action']

        if(action == "startconv"):
            
            self.setCaller(event.params["caller"])
            
            self.addEvent(self.subModules["SRAM-0"],{"action":"startread"},0)

        if(action == "finishread"):
            
            self.readBytes += 128
            
            if self.readBytes < 512:
 
                self.addEvent(self.subModules["SRAM-0"],{"action":"startread"},0)
                
            else:
                
                self.addEvent(self.subModules["MAC-0"],{"action":"startcompute"},0)
        
        if(action == "finishcompute"):
            
            self.addEvent(self.caller,{"action":"finishconv"},1)
                    
                

