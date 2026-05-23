from sim.basic import SimObj, process

from sim.module import SRAM, Bus, VPU

from sim.module import SubArray

from sim.utils.print import printError


class IMA(SimObj):

    def __init__(self, name = "",subarray_num = (3,4)):
        super(IMA,self).__init__(name)
        
        self.subarray_num = subarray_num

        self.subArrayIn = []
        
        for i in range(subarray_num[0]):
            
            tmp = []
            
            for j in range(subarray_num[1]):
        
                tmp.append(1)
                
            self.subArrayIn.append(tmp)
        
        self.finishedSubArray = 0
        
        self.finishedSubArrayLoad = 0
        
    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0",width = 256)
        
        for i in range(self.subarray_num[0]):
            
            for j in range(self.subarray_num[1]):
            
                name = "SubArray_"+str(i)+"_"+str(j)
            
                self.addModule(SubArray(name,256,256))
                self.bind(name,"Bus_0")
            
        self.IR_0 = SRAM(sizeInbyte = 1024)
        self.bind("IR_0","Bus_0")
        
        self.VPU_0 = VPU(size = 256)
        self.bind("VPU_0","Bus_0")
            
        
    @process
    def loadInput(self,event):
        
        action = event.action
              
        if(action == "start"):
            
            src = event.params['src']
                        
            self.addStartEvent(self.load,{"dst":self.IR_0(0),"src":src})
            
        if action == "finish":
            
            self.addFinishEvent()
               

    @process
    def saveOutput(self,event):
        
        #print(id(event.callfunc))
        action = event.action
        
        if(action == "start"):

            #self.printEvent(event)            
            dst = event.params['dst']
                        
            self.addStartEvent(self.save,{"src":self.VPU_0(0,dst['lenth']),"dst":dst})
            
            
        if (action == "finish"):

            self.addFinishEvent()
        
    @process
    def compute(self,event):  
                
        action = event.action
        caller = event.caller
                
        if(action == "start"):
                        
            for i in range(self.subarray_num[0]):
            
                for j in range(self.subarray_num[1]):    
                
                    name = "SubArray_"+str(i)+"_"+str(j)
                
                    if self.subArrayIn[i][j] == 1:
                
                        self.addStartEvent(self.subModules[name].compute) 
           
        if(action == "finish"):
            
            for i in range(self.subarray_num[0]):
            
                for j in range(self.subarray_num[1]):    
                
                    name = "SubArray_"+str(i)+"_"+str(j)                         
                                     
                    if caller == self.subModules[name].compute:
                
                        self.addStartEvent(self.subModules[name].save,{"dst":self.subModules[name](0), "src":self.VPU_0(0,32)})
                    
                    if caller == self.subModules[name].save:
                    
                        self.finishedSubArray += 1
                    
                        if self.finishedSubArray == 12:
                        
                            self.finishedSubArray = 0
                        
                            self.addStartEvent(self.VPU_0.compute)
                        
            if caller == self.VPU_0.compute:
                
                self.addFinishEvent()
    
    @process
    def streamData(self,event):
                
        action = event.action
        caller = event.caller
        
        if action == "start":
                
            for i in range(self.subarray_num[0]):
                
                for j in range(self.subarray_num[1]):
                
                    name = "SubArray_"+str(i)+"_"+str(j)             
              
                    last = "SubArray_"+str(i-1)+"_"+str(j) 
            
                    if i == 0:
                
                        self.addStartEvent(self.subModules[name].load, {"src":self.IR_0(0,256),"dst":self.subModules[name](0,256)})
            
                    else:
                
                        self.addStartEvent(self.subModules[name].load, {"src":self.subModules[last](0,256),"dst":self.subModules[name](0,256)}) 
        
        if action == "finish":
            
            for i in range(self.subarray_num[0]):
                
                for j in range(self.subarray_num[1]):
                
                    name = "SubArray_"+str(i)+"_"+str(j)                             
                                     
                    if caller == self.subModules[name].load:
                    
                        self.finishedSubArrayLoad += 1
                    
                        if self.finishedSubArrayLoad == 12:
                        
                            self.finishedSubArrayLoad = 0
                        
                            self.addFinishEvent()
    
    @process
    def matMul(self,event):
        
        action = event.action
        caller = event.caller
                
        if action == "start":
            
            self.src = event.params['src']
            self.dst = event.params['dst']
                                   
            self.addStartEvent(self.loadInput, {"src":self.src,"args": "to loadInput of 0."})

        if action == "finish":
                
            if caller == self.loadInput:
                
                self.addStartEvent(self.streamData)
                
            if caller == self.streamData:
                                                                 
                self.addStartEvent(self.compute)
                
            if caller == self.compute:

                self.addStartEvent(self.saveOutput, {"dst":self.dst['module'](0,256)})  
                
            if caller == self.saveOutput:
                                                                    
                self.addFinishEvent()
    
    
        
    def mapKernel(self,kernelCfg):
        
        row = int(kernelCfg.split("x")[0])
        col = int(kernelCfg.split("x")[1])
        
        for i in range(row):
            
            for j in range(col//32):
                
                self.subArrayIn[i][j] = 1
            

        

        
        
        
            
