from sim.basic import SimObj, process

from sim.module import SRAM, VPU, ReLU

class FU(SimObj):

    def __init__(self, name = "FU"):
        super(FU,self).__init__(name)
        
        

    def buildHW(self):
        
        self.VPU_0 = VPU(size = 256)
        
        self.ReLU_0 = ReLU(size = 256)
        
        self.bind("ReLU_0","VPU_0")
                
          
    @process
    def accumReLU(self,event): 
        
        action = event.action
        caller = event.caller
        
        if action == "start":
                            
            self.addStartEvent(self.VPU_0.compute)
            #self.addStartEvent(self.Tile_0.loadInputFeatureMaps, {"src":self.MEM_0(0,256*32),"args": "to loadInput of 1."})
          
        if action == "finish":
                                                                                 
            if caller == self.VPU_0.compute:
                
                self.addStartEvent(self.VPU_0.save, {"src":self.VPU_0(0,256),"dst":self.ReLU_0(0,256)})  
                
            if caller == self.VPU_0.save:
                                
                self.addStartEvent(self.ReLU_0.compute)
                
            if caller == self.ReLU_0.compute:
                
                self.addFinishEvent()
        
        
        
            
