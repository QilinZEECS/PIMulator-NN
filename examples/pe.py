from sim import SimObj

class PE(SimObj):
    
    def __init__(self, name):
        super(PE, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        
    def buildHW(self):
        
        pass
    
    def conv(self, event):
        
        action = event.params['action']
        caller = event.caller
        
        if(action == "start"):
            
            self.caller_conv = event.caller
            
            print(event.when,"ns,",self.name,"start to run convolution.")
            
            latency = event.params["H"] * event.params["W"]*1000
            
            self.addEvent(self.caller_conv,self.conv,{"action":"finish"},latency) 
            
        if(action == "reset"):
            
            print(event.when,"ns,",self.name,"finish to conv.")
            
            self.caller_conv = None
            
        if(action == "stop"):
            
            print(event.when,"ns,",self.name,"stops to conv.")
            
            self.caller_conv = None 
                    
                

