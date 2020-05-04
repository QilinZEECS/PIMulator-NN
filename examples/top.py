from sim import TopObj
from examples.tile import Tile

class Top(TopObj):
    """
    This simple accelerator has 2 PEs, each having a SRAM and a MAC
    SRAM send 512 bytes to MAC and then computes.
    When PE-0 finish its operations, PE-1 start.
    When PE-1 finish its operations, the simulation finishes.
    """
    def __init__(self, name = ""):
        super(Top,self).__init__(name)

    def buildHW(self):        
        self.addModule(Tile("Tile-0"))
        self.addModule(Tile("Tile-1"))

    def run(self,event):      
        
        action = event.params["action"]
        caller = event.caller
        if(action == "start"):
            
            print(event.when,"ns,","System start to run.")
            
            self.addEvent(self.subModules["Tile-0"].load,self.run,{"action":"start"},0)
            
        if(action == "finish"):
            if caller == self.subModules["Tile-0"].load:
                self.addEvent(caller,self.run,{"action":"reset"},0)
                self.addEvent(self.subModules["Tile-0"].conv,self.run,{"action":"start"},1)
            if caller == self.subModules["Tile-0"].conv:    
                self.addEvent(caller,self.run,{"action":"reset"},0)
                self.addEvent(self.subModules["Tile-1"].load,self.run,{"action":"start"},1)                                
            if caller == self.subModules["Tile-1"].load:    
                self.addEvent(caller,self.run,{"action":"reset"},0)
                self.addEvent(self.subModules["Tile-1"].conv,self.run,{"action":"start"},1)   
                
                
                
        
        
        
        
        
        
        
        
        
            