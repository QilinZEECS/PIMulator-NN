from sim import SimObj
from sim import process
from sim import MAC
from sim import SRAM
from sim import Bus

class MyDesign(SimObj):
    
    def __init__(self, name):
        super(MyDesign, self).__init__(name)
        # record how many bytes have been read from SRAM to MAC.
        
    def buildHW(self):
        
        self.addModule(MAC("MAC"))
        self.addModule(SRAM("W_BUF"))
        self.addModule(Bus("W_Bus"))
        self.bind("MAC","W_Bus")
        self.bind("W_BUF","W_Bus")

        self.addModule(SRAM("IN_BUF"))
        self.addModule(Bus("IN_Bus"))
        self.bind("MAC","IN_Bus")
        self.bind("IN_BUF","IN_Bus")
        
        self.addModule(SRAM("OUT_BUF"))
        self.addModule(Bus("OUT_Bus"))
        self.bind("MAC","OUT_Bus")
        self.bind("OUT_BUF","OUT_Bus")        
    
    @process
    def conv(self, event):
        
        action = event.params['action']
        
        caller = event.caller
                     
        if(action == "start"):
            
            self.printEvent(event)
                          
            self.addStartEvent(self.subModules["MAC"].load,self.conv,{"io":"io-0","rd":self.subModules["MAC"].w_reg, "rs":self.subModules["W_BUF"],"args":"read data from W_BUF to MAC."})

        if(action == "finish"):
            
            if caller == self.subModules["MAC"].load:
                
                io = event.params["io"]
                
                if io == "io-0":
                    
                   self.addStartEvent(self.subModules["MAC"].load,self.conv,{"io":"io-1","rd":self.subModules["MAC"].in_reg, "rs":self.subModules["IN_BUF"],"args":"read data from IN_BUF to MAC."})
                   
                if io == "io-1":
                    
                   self.addStartEvent(self.subModules["MAC"].compute,self.conv,{"args":"compute."})
                                       
            if caller == self.subModules["MAC"].compute:
                
                self.addStartEvent(self.subModules["MAC"].save,self.conv,{"io":"io-2","rd":self.subModules["MAC"].out_reg, "rs":self.subModules["OUT_BUF"],"args":"write data from MAC to OUT_BUF."})
                   
 
            if caller == self.subModules["MAC"].save: 
                
                self.addFinishEvent(self.conv,1)                       
         
                    
                

