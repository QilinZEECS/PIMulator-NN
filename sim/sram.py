
from sim.memObj import MemObj

class SRAM(MemObj):
    
    def __init__(self,name,size_byte = 1024):
        
        super(SRAM,self).__init__(name)
        
        self.size_byte = size_byte
        
    def buildHW(self):
        
        self.data = []

    def process(self,event):

        action = event.params['action']
        
        if(action == "startread"):
            
            self.setCaller(event.params["caller"])
            #start the conv dataflow, we first read some data to MAC.
            self.addEvent(self.caller,{"action":"finishread"},4)
            
        if(action == "startwrite"):
            
            self.setCaller(event.params["caller"])
            #start the conv dataflow, we first read some data to MAC.
            self.addEvent(self.caller,{"action":"finishwrite"},4)
                        


