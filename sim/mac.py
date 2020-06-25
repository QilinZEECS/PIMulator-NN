
from .simObj import SimObj
from .process import process

class MAC(SimObj):

    def __init__(self, name):
        super(MAC, self).__init__(name)
        
    def buildHW(self):
        
        self.w_reg = []
        self.in_reg = []
        self.out_reg = []
        
        
    @process
    def compute(self, event):
       
        action = event.params['action']
        
        if(action == "start"):

            self.addFinishEvent(self.compute,latency = 8)
                      

     