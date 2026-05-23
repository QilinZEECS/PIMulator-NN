from sim.basic import NNObj, process

from sim.module import SRAM, Bus, DRAMBank

from sim.arch.cnn.example_2.tile import Tile


class Top(NNObj):

    def __init__(self, name = "Top"):
       
        super(Top,self).__init__(name)
        
        
        
    def buildHW(self,tileNum = 16):  
        
        self.Bus_0 = Bus("Bus_0")
        
        self.tileNum = tileNum
        
        for i in range(tileNum):
            
            name = "Tile_" + str(i)
            self.addModule(Tile(name))
            self.bind(name,'Bus_0')

        self.MEM_0 = DRAMBank(sizeInbyte = 512*1024)
        self.bind("MEM_0","Bus_0")

          
    @process
    def run(self,event): 
        
        action = event.action
        caller = event.caller
        
        if action == "start":
            
            self.addStartEvent(self.subModules['Tile_0'].convRow, {"src":self.MEM_0(), "IFM": self.IFMCfg[0],"args": "to perform conv_0."})
            
        if action == "finish":
            
            for i in range(len(self.layerCfg)): 
                
                thisTile = 'Tile_' + str(i)
                
                if caller == self.subModules[thisTile].convRow:
                
                    if not self.convFinish(thisTile):
                        
                        print(thisTile,self.subModules[thisTile].inputRowIndex)
                    
                        self.addStartEvent(self.subModules[thisTile].convRow, {"src":self.subModules[thisTile].src, "IFM":self.IFMCfg[i],"args": "to perform conv_"+str(i)+"."})
                    
                    else:

                        self.printEvent(event)
                        
                        if i == len(self.layerCfg) - 1:
                            
                            self.addFinishEvent()
                                     

                    if i < len(self.layerCfg) - 1:
                        nextTile = 'Tile_' + str(i+1)

                        if self.convDataReady(nextTile):

                            self.addStartEvent(self.subModules[nextTile].convRow, {"src":self.subModules['Tile_' + str(i)].OBUF_0(), "IFM": self.IFMCfg[i+1],"W": self.layerCfg[i+1],"args": "to perform conv_"+str(i+1)+"."})

    
    def convDataReady(self,tilename):
        
        if self.subModules[tilename].inputRowIndex != self.subModules[tilename].inputRowSize:
                
            return False
            
        else:
            
            self.subModules[tilename].inputRowIndex = 0
                
            return True
    
    
    def convFinish(self, tilename):

        if self.subModules[tilename].inputRowIndex != self.subModules[tilename].inputRowSize:
                
            return False
            
        else:
            
            self.subModules[tilename].inputRowIndex = 0
                
            return True
            
                                
    
    def mapModel(self):
        
        i = 0
        
        for layeridx in range(len(self.layerCfg)):
                            
            name = 'Tile_'+ str(i)
                        
            self.subModules[name].mapLayer(self.layerCfg[layeridx],self.layerParallism[layeridx])
                
            i += 1

        
        
            
