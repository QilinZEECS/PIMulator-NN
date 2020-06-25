from sim import TopObj
from examples.mydesign_0.mydesign import MyDesign
from sim import process

class Top(TopObj):

    def __init__(self, name = ""):
        super(Top,self).__init__(name)
        
        self.conv_total = 10
        
        self.conv_id = 0

    def buildHW(self):
        
        self.addModule(MyDesign("MyDesign"))
    
    def initializeSW(self):
        
        #ifm = np.ones([3,32,32],dtypes = float)
        #self.map(ifm,self.subModules["MEM-0"])
        #self.map(conv1,"Tile-0")
        #self.map(conv2,"Tile-1")
        
        pass    
        
    @process
    def run(self,event):      
        
        action = event.params["action"]
        caller = event.caller
        
        if(action == "start"):
            
            self.addStartEvent(self.subModules["MyDesign"].conv,self.run,{"args":"to perform " +str(self.conv_id)+ " conv."})
        
        if(action == "finish"):
            
            if caller == self.subModules["MyDesign"].conv:
                
                self.conv_id += 1
                
                if self.conv_id < self.conv_total:
            
                    self.addStartEvent(self.subModules["MyDesign"].conv,self.run,{"args":"to perform " +str(self.conv_id)+ " conv."})
                    
                else:
                    
                    self.addFinishEvent(self.run,1)
                    
                    

                                