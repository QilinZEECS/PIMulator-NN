from sim.basic import SimObj, process

from sim.module import SRAM, Bus

from sim.arch.cnn.example_0.tile import Tile


class Acc(SimObj):

    def __init__(self, name = "Acc"):
        super(Acc,self).__init__(name)
        
        self.inputRowIndex = 0
        
        
        
        #self.inputColIndex = 0
        
        

    def buildHW(self,tile_Num = 16):  
                    
        self.Tile_0 = Tile()
        self.bind("Tile_0","Bus_0")
          
    @process
    def conv(self,event): 
        
        action = event.action
        caller = event.caller
        
        if action == "start":
            
            self.addStartEvent(self.Tile_0.loadInputFeatureMaps, {"src":self.MEM_0(0,256*32),"args": "to loadInput of 0."})
            #self.addStartEvent(self.Tile_0.loadInputFeatureMaps, {"src":self.MEM_0(0,256*32),"args": "to loadInput of 1."})
          
        if action == "finish":
                
            if caller == self.Tile_0.loadInputFeatureMaps:
                
                self.inputRowIndex += 1

                #self.printEvent(event)
                
                if self.inputRowIndex >= 1:
                                                 
                    self.addStartEvent(self.Tile_0.convRow,{"args": "to compute of row "+ str(self.inputRowIndex-1)+"."})
                
            if caller == self.Tile_0.convRow:

                self.printEvent(event)
                
                self.addStartEvent(self.Tile_0.saveOutputFeatureMaps, {"dst":self.MEM_0(1024,256*32),"args": "to saveOutput " + str(self.inputRowIndex)+"."})  
                
            if caller == self.Tile_0.saveOutputFeatureMaps:
                
                                
                if self.inputRowIndex == 32:
                    
                    self.inputRowIndex = 0
                
                    self.addFinishEvent()
                    
                else:
                    
                    self.addStartEvent(self.Tile_0.loadInputFeatureMaps, {"src":self.MEM_0(0,256*32),"args": "to loadInput of "+ str(self.inputRowIndex)+"."})                    

        

        
        
        
        
            
