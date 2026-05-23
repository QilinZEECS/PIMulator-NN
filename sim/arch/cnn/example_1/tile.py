from sim.basic import SimObj, process

from sim.module import SRAM, Bus

#from sim.arch.cnn.example_0.tile import Tile

import math

from sim.arch.cnn.example_1.ima import IMA
from sim.arch.cnn.example_1.fu import FU

class Tile(SimObj):

    def __init__(self, name = "",ima_Num = 24):
        
        super(Tile,self).__init__(name)
        
        self.IMANum = ima_Num
                
        self.inputColIndex = 0
        self.inputRowIndex = 0
        
        self.finishedIMA = 0
                        
        self.matrixSize = []

        for i in range(self.IMANum):
            
            self.matrixSize.append("")
                

    def buildHW(self):  

        self.Bus_0 = Bus("Bus_0")
                
        for i in range(self.IMANum):
                        
            name = "IMA_" + str(i)
            self.addModule(IMA(name))
            self.bind(name, "Bus_0")
            
        self.IBUF_0 = SRAM(sizeInbyte = 32*512*4)
        self.bind("IBUF_0","Bus_0")

        self.OBUF_0 = SRAM(sizeInbyte = 32*512*2)
        self.bind("OBUF_0","Bus_0")
        
        self.FU_0 = FU()
        self.bind("FU_0","Bus_0")
        
    
    @process
    def loadInputFeatureMaps(self,event):
        
        action = event.action
      
        if(action == "start"):
            
            src = event.params['src']
                        
            self.addStartEvent(self.load,{"dst":self.IBUF_0(0),"src":src})
            
        if action == "finish":
            
            self.addFinishEvent()

    @process
    def saveOutputFeatureMaps(self,event):
        
        action = event.action
        
        if(action == "start"):          

            dst = event.params['dst']
                        
            self.addStartEvent(self.save,{"src":self.OBUF_0(0,dst['lenth']),"dst":dst})
            
        if (action == "finish"):

            self.addFinishEvent()
            
            
    @process
    def convRow(self,event): 
        
        action = event.action
        caller = event.caller
        
        if action == "start":
                                    
            self.startIMA()
            
        if action == "finish":
            
            if self.IMAFinish(event):
                                                
                self.inputColIndex += self.parallelism
                        
                self.addStartEvent(self.FU_0.accumReLU)
                             
            if caller == self.FU_0.accumReLU:
                                    
                self.addStartEvent(self.FU_0.save,{"src":self.FU_0.ReLU_0(0,256),"dst":self.OBUF_0(0,256)})
            
            if caller == self.FU_0.save:
                                                        
                if self.inputColIndex >= self.inputColSize:
                    
                    self.inputColIndex = 0
                    
                    self.addFinishEvent()
                    
                else:
                    
                    self.startIMA()
                            
            
                            
    @process
    def conv(self,event):
        
        action = event.action
        caller = event.caller
                
        
        if action == "start":

            self.src = event.params['src']
            self.dst = event.params['dst']
            
            self.inputRowSize = int(event.params['IFM'].split("x")[0])
            self.inputColSize = int(event.params['IFM'].split("x")[1])
                        
            self.addStartEvent(self.loadInputFeatureMaps, {"src":self.src['module'](0,self.inputRowSize * self.ifmChannelSize)})

        if action == "finish":
                
            if caller == self.loadInputFeatureMaps:
                
                self.inputRowIndex += 1
                
                if self.inputRowIndex >= 1:
                                                 
                    self.addStartEvent(self.convRow,{"args": "to convolve of row ("+ str(self.inputRowIndex-2) + ","+ str(self.inputRowIndex-1)+","+ str(self.inputRowIndex) +")."})
                
            if caller == self.convRow:

                self.addStartEvent(self.saveOutputFeatureMaps, {"dst":self.dst['module'](0,self.inputRowSize*self.convOutSize),"args": "to saveOutput " + str(self.inputRowIndex)+"."})  
                
            if caller == self.saveOutputFeatureMaps:
                                
                if self.inputRowIndex == self.inputRowSize:
                    
                    self.inputRowIndex = 0
                                    
                    self.addFinishEvent()
                    
                else:
                    
                    self.addStartEvent(self.loadInputFeatureMaps, {"src":self.src['module'](0,self.inputRowSize * self.ifmChannelSize),"args": "to loadInput of "+ str(self.inputRowIndex)+"."})                    


    def startIMA(self):
        
        for i in range(self.IMAused):
                
            name = "IMA_" + str(i)
                
            self.addStartEvent(self.subModules[name].matMul, {"src":self.IBUF_0(0,min(self.ifmChannelSize,256)),"dst":self.FU_0.VPU_0(0),"args": "to perfom conv_0."})


    def IMAFinish(self,event):
        
        action = event.action
        caller = event.caller
    
        if action == "finish":
    
            for i in range(self.IMANum):
                
                name = "IMA_" + str(i)
    
                if caller == self.subModules[name].matMul:
                                                                                     
                    self.finishedIMA += 1  
                    
                    if self.finishedIMA == self.IMAused:
                        
                        self.finishedIMA = 0
                        
                        return True
                    
            return False
                
                
    def mapLayer(self,kernelCfg,parallelism):
        
        self.ifmChannelSize = int(kernelCfg.split("x")[2])
            
        self.kernelRowSize = int(kernelCfg.split("x")[0]) 
        self.kernelColSize = int(kernelCfg.split("x")[1])
        self.convOutSize = int(kernelCfg.split("x")[3])
        
        self.parallelism = parallelism
        
        i = 0 
        
        for col in range(self.kernelColSize):
            
            for out in range(math.ceil(self.convOutSize/128)):
                
                for xx in range(math.ceil(self.ifmChannelSize/256)):

                    name = "IMA_" + str(i)
            
                    self.subModules[name].mapKernel(str(self.kernelRowSize) +"x" + str(min(self.convOutSize,128)))
                
                    i += 1
                    
        self.IMAused = i
                

                
        
        
        
        
            
