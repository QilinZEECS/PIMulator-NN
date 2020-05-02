
from .event import Event

class SimObj(object):
    
    def __init__(self,name = ""):
        
        super(SimObj,self).__init__()

        self.name = name
        self.subModules = {}    
        self.eventQ = None    
        self.globalModules = None
        #record the event which is processing is called by which module
        self.caller = None
        
    def addEvent(self,target,params,latency):
        assert self.eventQ is not None
        params["caller"] = self
        curTick = self.eventQ.curTick
        event = Event(target, params, curTick + latency)
        self.eventQ.addEvent(event)

    def addModule(self, module):
        
        # add the subModule
        self.subModules[module.name] = module
        module.name =  self.name + "/"+ module.name
        assert self.globalModules is not None
        # pass the global module pointer to the submodule
        module.globalModules = self.globalModules
        module.eventQ = self.eventQ
        # add to the global module
        self.globalModules[module.name] = module

    def process(self,event):
        
        raise NotImplementedError

    def buildHW(self):
        
        raise NotImplementedError
    
    def setCaller(self,caller):
        
        self.caller = caller
    
    def build(self):
        
        self.buildHW()
        
        if len(self.subModules) != 0:
            for module in self.subModules.values():
                module.build()
                
        
    
    def startup(self):  
        """
        * startup() is the final initialization call before simulation.
        * All state is initialized so this is the appropriate place to
        * schedule initial event(s) for objects that need them.
        """
        return
                                   
        
       

     