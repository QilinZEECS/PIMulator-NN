from sim import SimObj
from sim import XB
from sim import SRAM
from sim import Bus
from sim import process

from sim.port import Port

class IMA(SimObj):
    
    def __init__(self, name):
        super(IMA, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        self.readBytes = 0
        self.writeBytes = 0
        
    def buildHW(self):
        # add Bus
        self.addModule(Bus("Bus-0"))
        # add XB
        self.addModule(XB("XB-0"))
        self.bind("XB-0","Bus-0")
        self.addModule(XB("XB-1"))
        self.bind("XB-1","Bus-0")
        self.addModule(XB("XB-2"))
        self.bind("XB-2","Bus-0")
        self.addModule(XB("XB-3"))
        self.bind("XB-3","Bus-0")
        # add SRAM,1024Byte
        self.addModule(SRAM("IR-0",1024))
        self.bind("IR-0","Bus-0")
        self.addModule(SRAM("OR-0",1024))
        self.bind("OR-0","Bus-0")

                  
    @process                                  
    def vmm(self, event):
           
        action = event.params['action']
        caller = event.caller
        
        #self.printEvent(event)
        
        if(action == "start"): 
            
            self.addStartEvent(self.subModules["XB-0"].load,self.vmm,{"rd":self.subModules["XB-0"].inputReg, "rs":self.subModules["IR-0"],"args":"read data from IR-0 to XB-0."})
            self.addStartEvent(self.subModules["XB-1"].load,self.vmm,{"rd":self.subModules["XB-1"].inputReg, "rs":self.subModules["IR-0"],"args":"read data from IR-0 to XB-1."})
            self.addStartEvent(self.subModules["XB-2"].load,self.vmm,{"rd":self.subModules["XB-2"].inputReg, "rs":self.subModules["IR-0"],"args":"read data from IR-0 to XB-2."})
            self.addStartEvent(self.subModules["XB-3"].load,self.vmm,{"rd":self.subModules["XB-3"].inputReg, "rs":self.subModules["IR-0"],"args":"read data from IR-0 to XB-3."})

        if(action == "finish"):
            
            for i in range(4):
                
                name = "XB-" + str(i)
            
                if caller == self.subModules[name].load:
                    self.addStartEvent(self.subModules[name].compute, self.vmm,{"args":"computation of " + name})                    
                if caller == self.subModules[name].compute:
                    self.addStartEvent(self.subModules[name].save,self.vmm,{"rs":self.subModules["OR-0"],"args":"write data from " + name + " to OR-0."})

            if caller == self.subModules["XB-3"].save: 

                self.addFinishEvent(self.vmm,1)                       
