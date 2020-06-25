from sim import SimObj
from sim import XB
from sim import SRAM
from sim import process

class IMA(SimObj):
    
    def __init__(self, name):
        super(IMA, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        self.readBytes = 0
        self.writeBytes = 0
        
    def buildHW(self):
        # add XB
        self.addModule(XB("XB-0"))
        self.addModule(XB("XB-1"))
        self.addModule(XB("XB-2"))
        self.addModule(XB("XB-3"))
        # add SRAM,1024Byte
        self.addModule(SRAM("IR-0",1024))
        self.addModule(SRAM("OR-0",1024))
                        
    @process                                  
    def vmm(self, event):
           
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"): 
              
            self.addStartEvent(self.subModules["IR-0"].read,self.vmm,{"rs":self.subModules["XB-0"].inputReg,"args":"read data from IR-0 to XB-0."})
            #self.addStartEvent(self.subModules["IR-0"].read,self.vmm,{"rs":self.subModules["XB-1"].inputReg,"args":"read data from IR-0 to XB-1."})
            #self.addStartEvent(self.subModules["IR-0"].read,self.vmm,{"rs":self.subModules["XB-2"].inputReg,"args":"read data from IR-0 to XB-2."})
            #self.addStartEvent(self.subModules["IR-0"].read,self.vmm,{"rs":self.subModules["XB-3"].inputReg,"args":"read data from IR-0 to XB-3."})

        if(action == "finish"):
            
            if caller == self.subModules["IR-0"].read:
                #if "XB-0" in event.params["args"]:
                self.addStartEvent(self.subModules["XB-0"].compute, self.vmm)
        
            if caller == self.subModules["XB-0"].compute:

                self.addStartEvent(self.subModules["OR-0"].write,self.vmm,{"rs":self.subModules["XB-0"].outputReg,"args":"write data from XB-0 to OR-0."})
                
            if caller == self.subModules["OR-0"].write:
                
                self.addFinishEvent(self.vmm,1)
                    