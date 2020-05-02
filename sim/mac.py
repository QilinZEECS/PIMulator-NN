
from sim.simObj import SimObj

class MAC(SimObj):

    def __init__(self, name):
        super(MAC, self).__init__(name)
        
    def buildHW(self):
        
        self.reg = []

    def process(self, event):
       
        action = event.params['action']
        
        if(action == "startcompute"):
            self.setCaller(event.params["caller"])
            self.addEvent(self.caller,{"action":"finishcompute"},8) 

