from sim import SimObj
from sim import XB
from sim import SRAM

class IMA(SimObj):
    
    def __init__(self, name):
        super(IMA, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        self.readBytes = 0
        self.writeBytes = 0
        
    def buildHW(self):
        # add MAC
        self.addModule(XB("XB-0"))             
        # add SRAM,1024Byte
        self.addModule(SRAM("IR-0",1024))
        self.addModule(SRAM("OR-0",1024))
        
    def load(self,event):
              
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):            

            print(event.when,"ns,",self.name,"start to load local Feature Maps to IR-0.")
            
            self.caller_load = caller
            
            self.addEvent(self.subModules["IR-0"].write,self.load,{"action":"start"},0)

        if(action == "finish"):
            
            if caller == self.subModules["IR-0"].write:
                
                self.addEvent(caller, self.load,{"action":"reset"},0)
                                         
                self.addEvent(self.caller_load,self.load,{"action":"finish"},1)
                
        if(action == "reset"):
                   
            self.caller_load = None
                
            print(event.when,"ns,",self.name,"finish to load local Feature Maps to IR-0.")
            
        if(action == "stop"):
            
            self.caller_load = None
            
            print(event.when,"ns,",self.name,"stops to load local Feature Maps to IR-0.")
                                        
    def vmm(self, event):
        
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"): 
            
            print(event.when,"ns,",self.name,"start to compute vmm of local Feature maps.")
        
            self.caller_vmm = caller
            
            self.addEvent(self.subModules["IR-0"].read,self.vmm,{"action":"start"},0)

        if(action == "finish"):
            
            if caller == self.subModules["IR-0"].read:
                
                self.addEvent(caller, self.vmm,{"action":"reset"},0)
                                
                self.addEvent(self.subModules["XB-0"].compute, self.vmm,{"action":"start"},1)
        
            if caller == self.subModules["XB-0"].compute:
                
                self.addEvent(caller, self.vmm,{"action":"reset"},0)
                
                self.addEvent(self.subModules["OR-0"].write,self.vmm,{"action":"start"},1)
                
            if caller == self.subModules["OR-0"].write:
                
                self.addEvent(caller, self.vmm,{"action":"reset"},0)
                         
                self.addEvent(self.caller_vmm,self.vmm,{"action":"finish"},1)
                    
        if action == "reset":
                
            print(event.when,"ns,",self.name,"finish to compute vmm of local Feature maps.")
                
            self.caller_vmm = None

        if(action == "stop"):
            
            self.caller_load = None
            
            print(event.when,"ns,",self.name,"stops to compute vmm of local Feature maps.")