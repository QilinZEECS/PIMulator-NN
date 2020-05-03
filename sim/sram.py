
from sim.memObj import MemObj

class SRAM(MemObj):
    
    def __init__(self,name,size_byte = 1024):
        
        super(SRAM,self).__init__(name)
        
        self.size_byte = size_byte
        
    def buildHW(self):
        
        self.data = []

    def read(self,event):

        action = event.params['action']
        
        if(action == "start"):
            
            self.caller_read = event.caller
            #start the conv dataflow, we first read some data to MAC.
            
            self.addEvent(self.caller_read,self.read,{"action":"finish"},4)
            

    def write(self,event):

        action = event.params['action']
        
        if(action == "start"):
            
            self.caller_write = event.caller
            #start the conv dataflow, we first read some data to MAC.
            
            #print("xxxxxxxxxxxxxxxxxxx")
            
            self.addEvent(self.caller_write,self.write,{"action":"finish"},8)
            

