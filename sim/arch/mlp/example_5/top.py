from sim.basic import TopObj, process

from sim.module import SRAM, Bus

from sim.module import SubArray

class Top(TopObj):

    def __init__(self, name = "Top"):
        super(Top,self).__init__(name)
        
        self.finishedSubArrayNum = 0
              
        self.subArrayIn = {'SubArray_0':['IR_0',0,256],'SubArray_1':['IR_0',0,256],'SubArray_2':['IR_0',0,256]}

        self.subArrayOut = {'SubArray_0':['OR_0',0,256],'SubArray_1':['OR_0',256,256],'SubArray_2':['OR_0',512,256]}
                

    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        # add XB
        self.SubArray_0 = SubArray()
        self.bind("SubArray_0","Bus_0")
        
        self.SubArray_1 = SubArray()
        self.bind("SubArray_1","Bus_0")
        
        self.SubArray_2 = SubArray()
        self.bind("SubArray_2","Bus_0")
        
        self.SubArray_3 = SubArray()
        self.bind("SubArray_3","Bus_0")
        
        self.IR_0 = SRAM(sizeInbyte = 1024)
        self.bind("IR_0","Bus_0")

        self.OR_0 = SRAM(sizeInbyte = 1024)
        self.bind("OR_0","Bus_0")
                
          
    @process
    def run(self,event):  
                
        action = event.action
        caller = event.caller
        
        if(action == "start"):
            
            for i in range(4):
                
                name = "SubArray_" + str(i)
                
                if name in self.subArrayIn.keys():
                    
                    module = self.subArrayIn[name][0]
                    addr = self.subArrayIn[name][1]
                    lenth = self.subArrayIn[name][2]
                    self.addStartEvent(self.subModules[name].load, {"dst":self.subModules[name](0), "src":self.subModules[module](addr, lenth), "args":"to load data from " + module + " to "+ name + "."}) 
            
            self.printEvent(event)
            
        if(action == "finish"):
            
            for i in range(4):
                
                name = "SubArray_" + str(i)
                            
                if caller == self.subModules[name].load:
                                
                    self.addStartEvent(self.subModules[name].compute,{"args":"to perform matrix computation of "+name+"."})

                    self.printEvent(event)
                 
                if caller == self.subModules[name].compute:
                    
                    module = self.subArrayOut[name][0]
                    addr = self.subArrayOut[name][1]
                    lenth = self.subArrayOut[name][2]
                
                    self.addStartEvent(self.subModules[name].save,{"src":self.subModules[name](256,lenth), "dst":self.subModules[module](addr),"args":"to save data from "+ name + " to " + module+"."}) 

                    self.printEvent(event)
                
                if caller == self.subModules[name].save:   
                    
                    self.finishedSubArrayNum += 1

                    if self.finishedSubArrayNum == len(self.subArrayIn):
                        
                        self.finishedSubArrayNum = 0 
                        
                        self.addFinishEvent()
                    
                        
                    self.printEvent(event)