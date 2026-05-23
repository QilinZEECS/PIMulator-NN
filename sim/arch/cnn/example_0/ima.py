from sim.basic import SimObj, process

from sim.module import SRAM, Bus

from sim.module import SubArray

from sim.utils.print import printError


class IMA(SimObj):

    def __init__(self, name = "",subarray_num = 16):
        super(IMA,self).__init__(name)
        
        self.subarray_num = subarray_num

        self.subArrayIn = []
        
        for i in range(subarray_num):
        
            self.subArrayIn.append(0)
        
        self.finishedSubArray = 0
        
    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        
        for i in range(self.subarray_num):
            
            name = "SubArray_"+str(i)
            
            self.addModule(SubArray(name,256,256))
            self.bind(name,"Bus_0")
            
        self.IR_0 = SRAM(sizeInbyte = 256)
        self.bind("IR_0","Bus_0")

        self.OR_0 = SRAM(sizeInbyte = 256)
        self.bind("OR_0","Bus_0")
        
            
        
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
                        
            self.addStartEvent(self.save,{"src":self.OR_0(0,dst['lenth']),"dst":dst})
            
            
        if (action == "finish"):

            self.addFinishEvent()
        
    @process
    def compute(self,event):  
                
        action = event.action
        caller = event.caller
                
        if(action == "start"):
                        
            for i in range(self.subarray_num):
                
                name = "SubArray_"+str(i)                
                
                if self.subArrayIn[i] == 1:
                
                    self.addStartEvent(self.subModules[name].load, {"dst":self.subModules[name](0), "src":self.IR_0(0,256)})
           
        if(action == "finish"):
            
            for i in range(self.subarray_num):
                
                name = "SubArray_"+str(i)               
                            
                if caller == self.subModules[name].load:
                
                    self.addStartEvent(self.subModules[name].compute)                 
                                     
                if caller == self.subModules[name].compute:
                
                    self.addStartEvent(self.subModules[name].save,{"dst":self.subModules[name](0), "src":self.OR_0(0,32)})
                    
                if caller == self.subModules[name].save:
                    
                    self.finishedSubArray += 1
                    
                    if self.finishedSubArray == sum(self.subArrayIn):
                        
                        self.finishedSubArray = 0
                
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
                                                                 
                self.addStartEvent(self.compute)
                
            if caller == self.compute:

                self.addStartEvent(self.saveOutput, {"dst":self.dst['module'](0,256)})  
                
            if caller == self.saveOutput:
                                                                    
                self.addFinishEvent()
    
    
    @process
    def matMulPipeline(self,event):
        
        action = event.action
        caller = event.caller
                
        if action == "start":
            
            self.src = event.params['src']
            self.dst = event.params['dst']
                                   
            self.addStartEvent(self.loadInput, {"src":self.src,"args": "to loadInput of 0."})

        if action == "finish":
                
            if caller == self.loadInput:
                
                self.addFinishEvent()
                                                                 
                self.addStartEvent(self.compute)
                
            if caller == self.compute:

                self.addStartEvent(self.saveOutput, {"dst":self.dst['module'](0,256)})  
                
                self.addFinishEvent()
                
            if caller == self.saveOutput:
                                                                    
                self.addFinishEvent()
    
    
        
    def mapMatrix(self,matrixCfg):
        
        row = int(matrixCfg.split("x")[0])
        col = int(matrixCfg.split("x")[1])
        
        if col > 512:
            
            printError("IMA could not support matrix with columnSize greater than 512.")

        if row > 512:
            
            printError("IMA could not support matrix with rowSize greater than 256.")


        tmpcol = col
        
        i = 0
        
        while(tmpcol > 0):
        
            self.subArrayIn[i] = 1
            
            tmpcol -= 32
            
            i += 1
            
            

        

        
        
        
            
