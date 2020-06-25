
from sim.simObj import SimObj

class CDRAM(SimObj):
    
    def __init__(self,name,size_byte = 1024):
        
        super(XB,self).__init__(name)
        
        self.size_byte = size_byte
        
    def buildHW(self):
        
        self.data = []

    def compute(self, event):
       
        action = event.params['action']
        
        if(action == "start"):
            
            print(event.when,"ns,",self.name,"start to compute vmm.")
            
            self.caller_compute = event.caller
            
            self.addEvent(self.caller_compute,self.compute,{"action":"finish"},52) 
         
        if(action == "reset"):
            
            print(event.when,"ns,",self.name,"finish to compute fnv.")
            
            self.caller_compute = None
            
        if(action == "stop"):
            
            print(event.when,"ns,",self.name,"stops to compute fnv.")
            
            self.caller_compute = None

