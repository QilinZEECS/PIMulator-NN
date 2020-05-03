from sim import TopObj
from examples.pe import PE
from sim import EventQueue

class DSA(TopObj):
    """
    This simple accelerator has 2 PEs, each having a SRAM and a MAC
    SRAM send 512 bytes to MAC and then computes.
    When PE-0 finish its operations, PE-1 start.
    When PE-1 finish its operations, the simulation finishes.
    """
    def __init__(self, name = ""):
        super(DSA,self).__init__(name)

    def buildHW(self):        
        self.addModule(PE("PE-0"))
        self.addModule(PE("PE-1"))

    def startup(self):
        self.addEvent(self.run,"Simulator",{"action":"start"},0)

    def run(self,event):      

        print(event.when,"ns,",event.caller,event.params["action"])
        
        action = event.params["action"]
        caller = event.caller
        if(action == "start"):
            self.addEvent(self.subModules["PE-0"].load,self.run,{"action":"start"},0)
            
        if(action == "finish"):
            if caller == self.subModules["PE-0"].load:
                self.addEvent(self.subModules["PE-0"].conv,self.run,{"action":"start"},0)
            if caller == self.subModules["PE-0"].conv:    
                self.addEvent(self.subModules["PE-1"].load,self.run,{"action":"start"},0)                                
            if caller == self.subModules["PE-1"].load:    
                self.addEvent(self.subModules["PE-1"].conv,self.run,{"action":"start"},0)          
            