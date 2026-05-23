from sim.basic import TopObj, process

from sim.module import SRAM, Bus

from sim.module import SubArray

class TestArch(TopObj):

    def __init__(self, name = "Top"):
        super(Top,self).__init__(name)
        

    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        
        self.SubArray_0 = SubArray(256,256)
        self.bind("SubArray_0","Bus_0")
        
        self.MEM_0 = SRAM(sizeInbyte = 1024)
        self.bind("MEM_0","Bus_0")
                        
          
    @process
    def run(self,event):  
                
        action = event.action
        caller = event.caller
        
                        
        if(action == "start"):
                        
            self.addStartEvent(self.SubArray_0.load, {"src":self.MEM_0(0,256), "dst":self.SubArray_0(0),"args":"to load data."})          
            self.printEvent(event)
            
        if(action == "finish"):
                            
            if caller == self.SubArray_0.load:
                                
                self.addStartEvent(self.SubArray_0.compute,{"args":"to perform matrix computation."})

                self.printEvent(event)
                 
            if caller == self.SubArray_0.compute:
                
                self.addStartEvent(self.SubArray_0.save,{"src":self.SubArray_0(256,256), "dst":self.MEM_0(256),"args":"to save data."})

                self.printEvent(event)
                
            if caller == self.SubArray_0.save:   

                self.printEvent(event)
                
                self.addFinishEvent()
        
        
        
        
        
        
        
            