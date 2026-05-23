from sim.basic import TopObj, process

from sim.arch.nmp.ddr import DDR

from sim.module import Bus

from sim.module.cpu import CPU

import torch as t

import numpy as np

class Top(TopObj):

    def __init__(self, name = "Top"):
        super(Top,self).__init__(name)
        
        #self.index = [0,1,2,3]
        
        #self.batchOffset = [0]
        
        self.embeddings = None
        

    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        
        self.DDR_0 = DDR()
        self.bind("DDR_0","Bus_0")

        self.CPU_0 = CPU()
        self.bind("CPU_0","Bus_0")
    
    def mapInput(self,index,offset):
        
        self.index = list(index.data.numpy())
        self.batchOffset = list(offset.data.numpy())
            
    
    def mappEmbeddingBag(self,embTorch = None):
        
        embeddings = embTorch.weight.data.numpy()
        self.DDR_0.embeddingOutSize = 32
        
        data = embeddings.reshape(-1)

        
        self.DDR_0.subModules['MEM_0'].dataMem = data[0:1024*32]#embeddings.reshape(-1)
        self.DDR_0.subModules['MEM_1'].dataMem = data[1024*32:2048*32]
        #self.DDR_0.subModules['MEM_2'].dataMem = data[1024:1536*32]#embeddings.reshape(-1)
        #self.DDR_0.subModules['MEM_3'].dataMem = data[1536*32:2048*32]
          
    @process
    def run(self,event):  
                
        action = event.action
        caller = event.caller
        
        if(action == "start"):
            
            self.addStartEvent(self.DDR_0.sparseLengthSum,{'index':self.index,'batchOffset':self.batchOffset,'args':'to perform sparseLengthSum.'})
            
        if(action == "finish"):
                        
            if caller == self.DDR_0.sparseLengthSum:
                self.printEvent(event)
                self.addFinishEvent()
            #exit()
        
        
        
        
        
            
