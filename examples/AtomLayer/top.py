from sim import TopObj
from examples.AtomLayer.ima import IMA
from sim import SRAM
from sim import Bus
from sim import process

class Top(TopObj):

    
    def __init__(self, name = ""):
        super(Top,self).__init__(name)
        
        self.conv_idx = [0,0,0,0,0,0,0,0]

    def buildHW(self):  
        
        self.addModule(Bus("Bus-0"))
        self.addModule(IMA("IMA-0"))
        self.bind("IMA-0","Bus-0")
        self.addModule(IMA("IMA-1"))
        self.bind("IMA-1","Bus-0")
        self.addModule(IMA("IMA-2"))
        self.bind("IMA-2","Bus-0")
        self.addModule(IMA("IMA-3"))
        self.bind("IMA-3","Bus-0")
        self.addModule(IMA("IMA-4"))
        self.bind("IMA-4","Bus-0")        
        self.addModule(IMA("IMA-5"))
        self.bind("IMA-5","Bus-0")
        self.addModule(IMA("IMA-6"))
        self.bind("IMA-6","Bus-0")
        self.addModule(IMA("IMA-7"))
        self.bind("IMA-7","Bus-0")
        self.addModule(SRAM("MEM-0",1048576))
        self.bind("MEM-0","Bus-0")
        
    def initializeSW(self):
        
        self.ifm_config = [32*32,32*32,32*32,32*32,32*32,32*32,32*32,32*32]
        
        
          
    
    @process
    def run(self,event):      
        
        action = event.params["action"]
        caller = event.caller
        if(action == "start"):
            #self.printEvent(event)
            self.addStartEvent(self.subModules["IMA-0"].load,self.run,{"rd":self.subModules["IMA-0"].subModules["IR-0"],"rs":self.subModules["MEM-0"],"args":"to load IFM from MEM-0 to IMA-0."})
            
        if(action == "finish"):
                            
            for i in range(8):
                
                name = "IMA-" + str(i)

                if caller == self.subModules[name].load:
                    
                    self.addStartEvent(self.subModules[name].vmm,self.run)       
                
                if caller == self.subModules[name].vmm:                
                    
                    args = "to save IFM from MEM-0 to IMA-" + str(i) +" with conv_idx " + str(self.conv_idx[i])
                                
                    self.addStartEvent(self.subModules[name].save,self.run,{"rs":self.subModules["MEM-0"],"args":args})
                
                if caller == self.subModules[name].save:
                
                    self.conv_idx[i] += 1
                
                    if self.conv_idx[i] < self.ifm_config[i]:
                    
                        args = "to load IFM from MEM-0 to IMA-" + str(i) + " with conv_idx " + str(self.conv_idx[i])
                                                
                        self.addStartEvent(self.subModules[name].load,self.run,{"rd":self.subModules[name].subModules["IR-0"],"rs":self.subModules["MEM-0"],"args":args})
                    
                    else:
                                            
                        name = "IMA-" + str(i+1)
                                                
                        #self.conv_idx[i] = 0
                        
                        print(event.when,"ns, finsish to compute convolution of layer",i)

                       # print("start",name)
                        
                        if i < len(self.ifm_config) - 1:
                            
                            args = "to load IFM from MEM-0 to IMA-" + str(i+1)                        
                    
                            self.addStartEvent(self.subModules[name].load,self.run,{"rd":self.subModules[name].subModules["IR-0"],"rs":self.subModules["MEM-0"],"args":args})
                            
                        else:
                            
                            self.addFinishEvent(self.run,0)
            
        
        
        
        
        
        
        
        
        
        
            