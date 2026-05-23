from sim.basic import TopObj, process

from sim.module import SRAM, Bus

from sim.module import SubArray

class Top(TopObj):

    def __init__(self, name = "Top"):
        
        super(Top,self).__init__(name)
        
        self.finishedSubArrayNum = 0
        
    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        #add XB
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
                        
                self.addStartEvent(self.subModules[name].load, {"dst":self.subModules[name](0), "src":self.IR_0(i*256,256), "args":"to load data from IR_0 to "+ name + "."}) 
            
            self.printEvent(event)
            
        if(action == "finish"):
            
            for i in range(4):
                
                name = "SubArray_" + str(i)
                            
                if caller == self.subModules[name].load:
                                
                    self.addStartEvent(self.subModules[name].compute,{"args":"to perform matrix computation of "+ name +"."})

                    self.printEvent(event)
                 
                if caller == self.subModules[name].compute:
                
                    self.addStartEvent(self.subModules[name].save,{"src":self.subModules[name](256,256), "dst":self.OR_0(i*256),"args":"to save data from "+ name + " to OR_0."}) 

                    self.printEvent(event)
                
                if caller == self.subModules[name].save:   

                    if self.finishedSubArrayNum == 4:
                        
                       self.finishedSubArrayNum = 0 
                        
                       self.addFinishEvent()
                    
                    else:
                        
                        self.finishedSubArrayNum += 1
                        
                    self.printEvent(event)
        
        
        
        
        
        
        
            
