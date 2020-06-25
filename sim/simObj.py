
from .event import Event
from .port import Port
from functools import wraps
from copy import copy
from .process import process

class SimObj(object):
    
    def __init__(self,name = ""):
        
        super(SimObj,self).__init__()
        
        self.name = name
        self.subModules = {} 
        self.portList = {}
        self.eventQ = None    
        self.globalModules = None
        #record the event which is processing is called by which module
        self.eventInProgress = {}
        
        self.total_energy = 0
        
    def addEvent(self,callfunc,caller,params,latency):
        assert self.eventQ is not None
        if not "args" in params:
            params["args"] = ""
        curTick = self.eventQ.curTick
        event = Event(callfunc, caller, params, curTick + latency)
        #self.printEvent(event)
        self.eventQ.addEvent(event)

    def delayEvent(self,event,latency):
        #print("-------------------------------")
        #self.printEvent(event)
        assert self.eventQ is not None
        #print("delayEvent is called")
        curTick = self.eventQ.curTick
        delayedEvent = copy(event)
        #self.printEvent(delayedEvent)
        delayedEvent.setWhen(curTick + latency)
        #print("-----------------------------------------")
        self.eventQ.addEvent(delayedEvent)        
    
    def bind(self,module_name_0,module_name_1):
        
        port_id = len(self.subModules[module_name_0].portList)
        port_name_0 = "io-" + str(port_id)
        #print(port_name_0)
        
        self.subModules[module_name_0].addPort(Port(port_name_0))

        port_id = len(self.subModules[module_name_1].portList)
        port_name_1 = "io-" + str(port_id)
        #print(port_name_1)
        
        self.subModules[module_name_1].addPort(Port(port_name_1))
        
        self.subModules[module_name_0].portList[port_name_0].bind(self.subModules[module_name_1].portList[port_name_1])
        
    def getModuleFromPort(self,port_name):
        
        return self.portList[port_name].connect.module

    def addModule(self, module):
        
        assert isinstance(module,SimObj)
        
        # add the subModule
        self.subModules[module.name] = module
        module.name =  self.name + "/"+ module.name
        assert self.globalModules is not None
        # pass the global module pointer to the submodule
        module.globalModules = self.globalModules
        module.eventQ = self.eventQ
        # add to the global module
        self.globalModules[module.name] = module


    def addPort(self, port):
        
        assert isinstance(port,Port)

        self.portList[port.name] = port
        
        port.module = self

    def buildHW(self):
        
        raise NotImplementedError
        
        
    def build(self):
        
        self.buildHW()
        
        if len(self.subModules) != 0:
            for module in self.subModules.values():
                module.build()
                
    def printEvent(self,event):
        
        print(event.when,"ns,",self.name,event.params["action"], event.params["args"]) 
        
        #if event.when < 1e3:    
        #    print(event.when,"ns,",self.name,args)    
        #elif event.when < 1e6:
        #    print(event.when*1e-3,"us,",self.name,args)   
        #elif event.when < 1e9:
        #    print(event.when*1e-6,"ms",self.name,args)

    def startup(self):  
        """
        * startup() is the final initialization call before simulation.
        * All state is initialized so this is the appropriate place to
        * schedule initial event(s) for objects that need them.
        """
        return
    
    def addStartEvent(self,callfunc,caller,params = {}):
        
        params["action"] = "start"
        
        self.addEvent(callfunc, caller, params, 1)
        
        return

    def addStopEvent(self,callfunc,caller,params = {}):
        
        params["action"] = "stop"
        
        self.addEvent(callfunc, caller, params, 1)
        
        return        
        
    
    def addFinishEvent(self,caller,latency):
        
        eventInProgress = self.eventInProgress[caller.__name__]
        eventFinish = copy(eventInProgress)
        eventFinish.params["action"] = "finish"
        callfunc = eventFinish.callfunc
        eventFinish.callfunc = eventFinish.caller
        eventFinish.caller = callfunc
        self.delayEvent(eventFinish,latency)
        
        return
    
    def printHW(self,level = 0):

        str_ = ""
        
        for i in range(level):
            
            str_ += "-"
        
        str_ += self.name
      
        print(str_)
        
        for module in self.subModules.values():
                        
            module.printHW(level + 1) 

    def printEnergy(self,level = 0):
        
        str_ = ""
        
        for i in range(level):
            
            str_ += "-"
        
        str_ += self.name + ": " + self.formEnergy(self.total_energy)
      
        print(str_)
        
        for module in self.subModules.values():
                        
            module.printEnergy(level + 1) 
    
    def calculateEnergy(self):
        
        for module in self.subModules.values():
                        
            self.total_energy += module.calculateEnergy()
            
        return self.total_energy
    
    
    
    def formEnergy(self, energy):
                
        if energy < 1e-12:
            
            return str(round(energy * 1e15,2)) + " fJ"
        
        if energy < 1e-9:
            
            return str(round(energy * 1e12,2)) + " pJ"

        if energy < 1e-6:
            
            return str(round(energy * 1e9,2)) + " nJ"

        if energy < 1e-3:
            
            return str(round(energy * 1e6,2)) + " uJ"

        if energy < 1:
            
            return str(round(energy * 1e3,2)) + " mJ"

        if energy < 1e3:
            
            return str(round(energy,2)) + " J"
        #return
            
    @process
    def load(self,event):
                
        action = event.params['action']
        
        #self.printEvent(event)
        
        if(action == "start"):
            
            params = copy(event.params)
            
            params["op"] = "load"
            
            if params.get("io") is None:
                
                params["io"] = "io-0"
                    
            self.addStartEvent(self.getModuleFromPort(params["io"]).route,self.load,params)
            
        if(action == "finish"):
            
            self.addFinishEvent(self.load, 1)
            
    @process
    def save(self,event):
                
        action = event.params['action']
        
        #self.printEvent(event)
        
        if(action == "start"):
            
            params = copy(event.params)
            
            params["op"] = "save"

            if params.get("io") is None:
                
                params["io"] = "io-0"
            
            self.addStartEvent(self.getModuleFromPort(params["io"]).route,self.save, params)
            
        if(action == "finish"):
            
            self.addFinishEvent(self.save, 1)
                   
        

     