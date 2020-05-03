from sim import SimObj
from sim import MAC
from sim import SRAM

class PE(SimObj):
    
    def __init__(self, name):
        super(PE, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        self.readBytes = 0
        self.conv_num = 0
        self.writeBytes = 0
        
    def buildHW(self):
        # add MAC
        self.addModule(MAC("MAC-0"))             
        # add SRAM,1024Byte
        self.addModule(SRAM("SRAM-0",1024))
        
        
    def load(self,event):
              
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):            

            print(event.when,"ns,",event.caller,event.params["action"])
            
            self.caller_load = caller
            
            self.addEvent(self.subModules["SRAM-0"].write,self.load,{"action":"start"},0)

        if(action == "finish"):
            
            if caller == self.subModules["SRAM-0"].write:
                
                self.writeBytes += 128
                
                #print(self.writeBytes)
            
                if self.writeBytes < 512:
 
                    self.addEvent(self.subModules["SRAM-0"].write, self.load,{"action":"start"},0)
                    
                else:
                                         
                    self.addEvent(self.caller_load,self.load,{"action":"finish"},1)
                    
                    
    def conv(self, event):
        
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):            
        
            self.caller_conv = caller
            
            self.addEvent(self.subModules["SRAM-0"].read,self.conv,{"action":"start"},0)

        if(action == "finish"):
            
            if caller == self.subModules["SRAM-0"].read:
                
                self.readBytes += 128
            
                if self.readBytes < 512:
 
                    self.addEvent(self.subModules["SRAM-0"].read, self.conv,{"action":"start"},0)
                    
                else:
                
                    self.addEvent(self.subModules["MAC-0"].compute, self.conv,{"action":"start"},0)
        
            elif caller == self.subModules["MAC-0"].compute:
                            
                self.addEvent(self.caller_conv,self.conv,{"action":"finish"},1)
                    
                

