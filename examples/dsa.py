from sim import TopObj
from examples.pe import PE
from sim import EventQueue

class DSA(TopObj):

    def __init__(self, name = ""):
        super(DSA,self).__init__(name)

    def buildHW(self):        
        self.addModule(PE("PE-0"))
        self.addModule(PE("PE-1"))

    def run(self,event):      
        
        action = event.params["action"]
        caller = event.caller
        if(action == "start"):
            print(event.when,"ns,","System start to run.")
            self.addEvent(self.subModules["PE-0"].conv,self.run,{"action":"start","H":32,"W":32},0)
            
        if(action == "finish"):
            if caller == self.subModules["PE-0"].conv:    
                self.addEvent(caller,self.run,{"action":"reset"},0)
                self.addEvent(self.subModules["PE-1"].conv,self.run,{"action":"start","H":16,"W":16},1)
            if caller == self.subModules["PE-1"].conv:
                self.addEvent(caller,self.run,{"action":"reset"},0)

                                