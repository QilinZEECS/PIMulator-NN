from sim.event import Event

class SimObj(object):
    def __init__(self, name = ""):
        self.name = name
        self.type = None
        self.subModules = {}
        self.globalModules = None
        self.eventQueue = None

    def addEvent(self, callBackFunc, callBackParams, latency):
        assert self.eventQueue is not None
        curTick = self.eventQueue.curTick
        event = Event(callBackFunc, callBackParams, curTick + latency)
        self.eventQueue.addEvent(event)

    def addModule(self, module):
        # add the subModule
        self.subModules[module.name] = module
        assert(self.globalModules is not None)
        # pass the global module pointer to the submodule
        module.setGlobalModules(self.globalModules)
        module.eventQueue = self.eventQueue
        # add to the global module
        self.globalModules[module.name] = module
    
    def setGlobalModules(self, globalModules):
        self.globalModules = globalModules


    def getType(self):
        return self.type
    
    def build(self):
        # optional: build the module
        return
    
    def startup(self):  
        """
        * startup() is the final initialization call before simulation.
        * All state is initialized so this is the appropriate place to
        * schedule initial event(s) for objects that need them.
        """
        return
