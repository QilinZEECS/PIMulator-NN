from sim import TopObj
from examples.ISAAC.tile import Tile
from sim import process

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
        
    def initializeSW(self):
        
        pass
          
    @process
    def run(self,event):      
        
        action = event.params["action"]
        caller = event.caller
        if(action == "start"):
            #self.printEvent(event)
            self.addStartEvent(self.subModules["Tile-0"].conv,self.run,{"conv_size":4})
            
        if(action == "finish"):
            if caller == self.subModules["Tile-0"].conv:
                self.addStartEvent(self.subModules["Tile-1"].conv,self.run,{"conv_size":4})                       
            if caller == self.subModules["Tile-1"].conv: 
                self.printEvent(event)    
                
                
        
        
        
        
        
        
        
        
        
        
        
            