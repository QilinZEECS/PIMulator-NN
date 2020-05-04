from sim import SimObj
from examples.ima import IMA
from sim import SRAM

class Tile(SimObj):
    
    def __init__(self, name):
        super(Tile, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        self.conv_num = 0
        
    def buildHW(self):
        # add MAC
        self.addModule(IMA("IMA-0"))             
        # add SRAM,1024Byte
        self.addModule(SRAM("BUF-0",4096))
        
    def load(self,event):
              
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):            

            print(event.when,"ns,",self.name,"start to load Feature Maps to BUF-0.")
            
            self.caller_load = caller
            
            self.addEvent(self.subModules["BUF-0"].write,self.load,{"action":"start"},0)

        if(action == "finish"):
            
            if caller == self.subModules["BUF-0"].write:
                
                self.addEvent(caller,self.load,{"action":"reset"},0)
                                                         
                self.addEvent(self.caller_load,self.load,{"action":"finish"},1)
                
        if action == "reset":
                            
            print(event.when,"ns,",self.name,"finish to load Feature Maps to BUF-0.")
                
            self.caller_load = None
            
        if action == "stop":
            
            print(event.when,"ns,",self.name,"stop to load Feature Maps to BUF-0.")
                
            self.caller_load = None            
                                        
    def conv(self, event):
        
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):            
        
            self.caller_conv = caller
            
            print(event.when,"ns,",self.name,"start to compute convolution of local Feature Maps.")
            
            self.addEvent(self.subModules["IMA-0"].load,self.conv,{"action":"start"},0)

        if(action == "finish"):
            
            if caller == self.subModules["IMA-0"].load:
                
                self.addEvent(caller, self.conv,{"action":"reset"},0)                
                self.addEvent(self.subModules["IMA-0"].vmm, self.conv,{"action":"start"},1)
        
            if caller == self.subModules["IMA-0"].vmm:
                self.addEvent(caller, self.conv,{"action":"reset"},0)  
                self.addEvent(self.caller_conv,self.conv,{"action":"finish"},1)
                
        if action == "reset":
            
            print(event.when,"ns,",self.name,"finish to compute convolution of local Feature Maps.")
                
            self.caller_conv = None
            
        if action == "stop":
            
            print(event.when,"ns,",self.name,"stop to compute convolution of local Feature Maps.")
                
            self.caller_conv = None            
                    
                

