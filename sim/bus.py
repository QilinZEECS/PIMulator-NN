from sim.simObj import SimObj
from sim.process import process
from copy import copy

class Bus(SimObj):
    
    def __init__(self,name):
        
        super(Bus,self).__init__(name)
        
        
        
    def buildHW(self):
        
        pass
        
        
    @process
    def route(self,event):
                       
        action = event.params['action']
                
        if(action == "start"):
            
            params = copy(event.params)
            
            rs = params["rs"]
            
            op = params["op"]
            
            self.total_energy += 1e-10
            
            if op == "load":
                                        
                self.addStartEvent(rs.read,self.route, params)

            if op == "save":
                        
                self.addStartEvent(rs.write,self.route, params)
            
            
        if(action == "finish"):
            
            #print(self.eventInProgress["route"].caller)
            
            self.addFinishEvent(self.route,1)
            
                
                
