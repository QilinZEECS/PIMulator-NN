from sim.basic.topObj import TopObj
from sim.utils.print import printLogo
import torch.nn as nn

class NNObj(TopObj):
    
    def __init__(self,name = ""):
        
        super(NNObj,self).__init__(name)
        
        self.model = None
        
        self.input_tensor = None
        
        self.layerMap = []
        self.tileForLayer = {}
        
        
    def initializeSW(self):
        
        self.loadModel()
        self.loadInput()

            
    def layerFinish(self,layer_id):
        
        return self.conv_idx[self.layer_id] >= self.ifm_config[self.layer_id]
    
    def modelFinish(self):
        
        return self.layer_id >= len(self.ifm_config)
            
    
    def mapModel(self):
        
        raise NotImplementedError

    
    def loadModel(self):

        printLogo("Start to load model....")
        
        self.layerCfg = ['3x3x3x64','3x3x64x64','3x3x64x128','3x3x128x128','3x3x128x256','3x3x256x256','3x3x256x512','3x3x512x512','3x3x512x512','3x3x512x512']
        #self.layerCfg = ['3x3x512x512']

        self.layerParallism = [1,1,1,1,1,1,1,1,1,1]
        #self.layerParallism = [1]
        self.mapModel()
         
                
    def printModelMapFile(self):
        
        for i in range(len(self.layerCfg)):
            
            printLogo("Layer "+ str(i)+", " + self.layerCfg[i])
        
    def loadInput(self):
        
        printLogo("Start to load input tensor....")
        
        self.IFMCfg = ['32x32','32x32','16x16','16x16','8x8','8x8','4x4','4x4','2x2','2x2']
        #self.IFMCfg = ['8x8']#,'32x32','16x16','16x16','8x8','8x8','4x4','4x4','2x2','2x2']

                
        
