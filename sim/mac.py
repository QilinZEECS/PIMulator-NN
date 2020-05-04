
from sim.simObj import SimObj

class MAC(SimObj):

    def __init__(self, name):
        super(MAC, self).__init__(name)
        
    def buildHW(self):
        
        self.reg = []

    def compute(self, event):
       
        action = event.params['action']
        
        if(action == "start"):
            
            self.caller_compute = event.caller
            
            self.addEvent(self.caller_compute,self.compute,{"action":"finish"},8) 
            
        if(action == "reset"):
            
            print(event.when,"ns,",self.name,"finish to compute.")
            
            self.caller_compute = None
            
        if(action == "stop"):
            
            print(event.when,"ns,",self.name,"stops to compute.")
            
            self.caller_compute = None            

     