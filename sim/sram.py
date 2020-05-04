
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
            
            print(event.when,"ns,",self.name,"start to read Data.")
            
            self.caller_read = event.caller
            #start the conv dataflow, we first read some data to MAC.
            
            self.addEvent(self.caller_read,self.read,{"action":"finish"},4)
            
        if(action == "reset"):
            
            print(event.when,"ns,",self.name,"finish to read Data.")
            
            self.caller_read = None
                        
        if(action == "stop"):
            
            print(event.when,"ns,",self.name,"stops to read Data.")
            
            self.caller_read = None

    def write(self,event):

        action = event.params['action']
        
        if(action == "start"):
            
            print(event.when,"ns,",self.name,"start to write Data.")
            
            self.caller_write = event.caller
            #start the conv dataflow, we first read some data to MAC.
            
            self.addEvent(self.caller_write,self.write,{"action":"finish"},8)
            
        if(action == "reset"):
            
            print(event.when,"ns,",self.name,"finish to write Data.")
            
            self.caller_write = None
            
        if(action == "stop"):
            
            print(event.when,"ns,",self.name,"stops to write Data.")
            
            self.caller_write = None
