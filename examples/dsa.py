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

        self.addEvent(self.subModules["PE-0"],{"action":"startconv"},0)

    def process(self,event):
        
        action = event.params['action']
        caller = event.params["caller"]
        if(action == "finishconv"):
           
            if caller == self.subModules["PE-0"]:    
                
                self.addEvent(self.subModules["PE-1"],{"action":"startconv"},0)

            
            