from sim.basic import TopObj, process

from sim.module import SRAM, Bus, ReLU

from sim.module import SubArray

class Top(TopObj):

    def __init__(self, name = "Top"):
        super(Top,self).__init__(name)
        
        self.layer_id = 0

    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        
        self.SubArray_0 = SubArray(256,256)
        self.bind("SubArray_0","Bus_0")

        self.ReLU_0 = ReLU(256)
        self.bind("ReLU_0","Bus_0")

        self.SubArray_1 = SubArray(256,256)
        self.bind("SubArray_1","Bus_0")
        
        self.MEM_0 = SRAM(sizeInbyte = 512)
        self.bind("MEM_0","Bus_0")
                
          
    @process
    def run(self,event):      
        
        action = event.action
        caller = event.caller
        
        if(action == "start"):
                        
            self.addStartEvent(self.SubArray_0.load,{"dst":self.SubArray_0(0), "src":self.MEM_0(0,256),"args":"to load data to SubArray_0."})
            
            self.printEvent(event)
            
        if(action == "finish"):
                            
            if caller == self.SubArray_0.load:
                
                self.addStartEvent(self.SubArray_0.compute,{"args":"to perform computation of SubArray_0."})

                self.printEvent(event)
                 
            if caller == self.SubArray_0.compute:
                
                self.addStartEvent(self.SubArray_0.save, {"src":self.SubArray_0(256,256), "dst":self.MEM_0(0),"args":"to save data to MEM_0."})

                self.printEvent(event)
                
            if caller == self.SubArray_0.save:   

                self.printEvent(event)
                
                self.addStartEvent(self.ReLU_0.load, {"dst":self.ReLU_0(0), "src":self.MEM_0(0,256),"args":"to load data to ReLU_0."})
        
            if caller == self.ReLU_0.load:   

                self.printEvent(event)
                
                self.addStartEvent(self.ReLU_0.compute, {"args":"to perform computation of ReLU."})       
        
            if caller == self.ReLU_0.compute:
                
                self.addStartEvent(self.ReLU_0.save, {"src":self.ReLU_0(256,256), "dst":self.MEM_0(0),"args":"to save data to MEM_0."})

                self.printEvent(event)
                
            if caller == self.ReLU_0.save:   

                self.printEvent(event)
                
                self.addStartEvent(self.SubArray_1.load, {"dst":self.SubArray_1(0), "src":self.MEM_0(0,256),"args":"to load data to ReLU_0."})       
        
            if caller == self.SubArray_1.load:   

                self.printEvent(event)
                
                self.addStartEvent(self.SubArray_1.compute, {"args":"to perform computation of SubArray_1."})       
        
            if caller == self.SubArray_1.compute:
                
                self.addStartEvent(self.SubArray_1.save, {"src":self.SubArray_1(256,256), "dst":self.MEM_0(0),"args":"to save data to MEM_0."})

                self.printEvent(event)
                
            if caller == self.SubArray_1.save:   

                self.printEvent(event)
                
                self.addFinishEvent()         
        
            
