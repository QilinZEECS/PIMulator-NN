
from .event import Event
from .port import Port
from .process import process
from sim.utils.print import printLogo,printError
from sim.utils.format import formatLatency, formatArea, formatEnergy
import sim.config as cfg
import numpy as np
from copy import copy

class SimObj(object):
    
    def __init__(self,name = ""):
        
        super(SimObj,self).__init__()
        
        self.name = name
        self.subModules = {} 
        self.portList = {}
        self.eventQ = None    
        self.globalModules = None
        self.processCalling = None
        #record the event which is processing is called by which module
        self.eventInProgress = {}
        
        
        #simulation backend related variables
        self.circuit = None
                                 
        self.readEnergyInJ = 0
        self.writeEnergyInJ = 0
        self.readLatencyIntick = 1
        self.writeLatencyIntick = 1 
               
        
        self.processTimeIntick = {}
        self.energyInJ = 0
        self.areaInm2 = 0
        
    def addEvent(self,action, callfunc,caller,callmodule, params,latencyIntick):
        
        assert self.eventQ is not None
        
        if not "args" in params:
        
            params["args"] = ""
        
        curTick = self.eventQ.curTick
        event = Event(callfunc, caller,callmodule, params, curTick + latencyIntick)
        event.setAction(action)
        #self.printEvent(event)
        self.eventQ.addEvent(event)

    

    def delayEvent(self,event,latencyIntick):
        #print("-------------------------------")
        #self.printEvent(event)
        assert self.eventQ is not None
        #print("delayEvent is called")
        curTick = self.eventQ.curTick
        delayedEvent = event.copy()
        #self.printEvent(delayedEvent)
        delayedEvent.setWhen(curTick + latencyIntick)
        #print("-----------------------------------------")
        self.eventQ.addEvent(delayedEvent)        
        
    
    def bind(self,module_name_0,module_name_1,port_name_0 = None, port_name_1 = None):
        
        if port_name_0 == None:
                    
            port_name_0 = "io" +  "_" + module_name_1
                    
            self.subModules[module_name_0].addPort(Port(port_name_0))

        if port_name_1 == None:

            port_name_1 = "io" +  "_" + module_name_0

            self.subModules[module_name_1].addPort(Port(port_name_1))
        
        self.subModules[module_name_0].portList[port_name_0].bind(self.subModules[module_name_1].portList[port_name_1])
        
    def getModuleFromPort(self,port_name):
        
        return self.portList[port_name].connect.module

    def addModule(self, module):
        
        assert isinstance(module,SimObj)
        
        self.subModules[module.name] = module
        # add the subModule
        module.name =  self.name + "/"+ module.name
        assert self.globalModules is not None
        # pass the global module pointer to the submodule
        module.globalModules = self.globalModules
        module.eventQ = self.eventQ
        #print(id(self.eventQ),id(module.eventQ))
        # add to the global module
        self.globalModules[module.name] = module
        
    def addPort(self, port):
        
        assert isinstance(port,Port)
        
        self.portList[port.name] = port
        
        port.module = self

    def buildHW(self):
        
        raise NotImplementedError
        
    def __setattr__(self, name, value):
        
        if isinstance(value, SimObj):
            
            value.name = name
            
            self.addModule(value)           
        
        object.__setattr__(self, name, value)
        
                
    def build(self):
        
        self.buildHW()
        
        if len(self.subModules) != 0:
           
            for module in self.subModules.values():
            
                module.build()                
                
    def printEvent(self,event,args = ""):
        
        time = formatLatency(event.when)
        
        printLogo(time + ", "+ self.name +": "+ event.action + " " + event.params["args"] + args) 

            
    def addStartEvent(self,callfunc,params = {},name = None):
                
        self.addEvent("start",callfunc, self.processCalling, self,params, 0)


    def addStopEvent(self,callfunc,params = {}):
                
        self.addEvent("stop",callfunc, self.processCalling, self,params, 0)
   
        
    def addReceivedEvent(self,event):
        
        #print(self.name, self.eventQ)
        
        eventReceived = event.copy()
        eventReceived.setAction("received")
        callfunc = eventReceived.callfunc
        eventReceived.callfunc = eventReceived.caller
        eventReceived.caller = callfunc
        self.delayEvent(eventReceived,1)
        
        return

    def addFinishEvent(self,latencyIntick=0):
        
        #print(self.name)
        
        #print("xxxxxxx",id(self.eventQ))
        
        eventInProgress = self.eventInProgress[self.processCalling.__name__]
        eventFinish = eventInProgress.copy()
        eventFinish.setAction("finish")
        callfunc = eventFinish.callfunc
        eventFinish.callfunc = eventFinish.caller
        eventFinish.caller = callfunc
        
        self.delayEvent(eventFinish,latencyIntick)

        #print(self.name,eventFinish.callfunc,self.eventQ.queue)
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
        
        str_ = "            "
        
        for i in range(level):
            
            str_ += "-"
            
        str_ += self.name + ": " + formatEnergy(self.ENERGY)
      
        print(str_)
        
        if level != -1:
        
            for module in self.subModules.values():
                        
                module.printEnergy(level + 1) 
            
    def printLatency(self,level = 0):
        
        str_ = "            "
        
        for i in range(level):
            
            str_ += "-"
            
        for proc in self.processTimeIntick.keys():
    
            str__ = str_ + self.name +"."+ proc+ ": " + formatLatency(self.processTimeIntick[proc])
      
            print(str__)
            
        if level != -1:
        
            for module in self.subModules.values():
                        
                module.printLatency(level + 1) 

    def printArea(self,level = 0):
        
        str_ = "            "
        
        for i in range(level):
            
            str_ += "-"
            
        
        str_ += self.name + ": " + formatArea(self.AREA)
      
        print(str_)
        
        if level != -1:
        
            for module in self.subModules.values():
                        
                module.printArea(level + 1) 
    
    
    def calculateEnergy(self):
        
        self.ENERGY = self.energyInJ
                
        for module in self.subModules.values():
                        
            self.ENERGY += module.calculateEnergy()
            
        return self.ENERGY
    
    
    def calculateArea(self):
        
        self.AREA = self.areaInm2
        
        for module in self.subModules.values():
                        
            self.AREA += module.calculateArea()
            
        return self.AREA    
    

    def __call__(self,addr = None,lenth = None):
        
                            
        if(addr == None):
                
            args =  {'module':self,"addrForTargetData":0,"lenth": 1, "targetData":self.assignAddress(0)['targetData']}
                            
        if(lenth == None):
                
            args =  {'module':self,"addrForTargetData":self.assignAddress(addr)['newAddr'],"lenth": 1, "targetData":self.assignAddress(addr)['targetData']}
            
        else:

            args =  {'module':self,"addrForTargetData":self.assignAddress(addr)['newAddr'],"lenth": lenth, "targetData":self.assignAddress(addr)['targetData']}
            
        if isinstance(args['targetData'],SimObj):
                    
            args['type'] = 'subModule'
                    
        else:
                    
            args['type'] = 'moduleReg'
                                
        return args
                
        
    def assignAddress(self,addr):
        
        raise NotImplementedError
    

    def tracePower(self):
        
        self.TEMPENERGY = self.energyInJ
        
        for submodule in self.subModules.values():
                        
            self.TEMPENERGY += submodule.tracePower()
            
        return self.TEMPENERGY
    
    @process
    def load(self,event):
                
        if not "src" in event.params.keys():
                
            self.printEvent(event)
            
            printError("To load a data, you must specify the data source.")                

        if not "dst" in event.params.keys():
                
            self.printEvent(event)
            
            printError("To load a data, you must specify the data destination.")   

        src = event.params['src']

        dst = event.params['dst']
        
        if dst['lenth'] != src['lenth']:
            
            dst.update({'lenth':src['lenth']})
                                                            
        if not 'addrForTargetData' in src.keys():
                    
            self.printEvent(event)
            
            printError("You did not specify the detailed address of "+src['module'].name+" for function simulation.")

        if not 'addrForTargetData' in dst.keys():
                    
            self.printEvent(event)
            
            printError("You did not specify the detailed address of "+dst['module'].name+" for function simulation.")
        
        if list(self.portList.keys()) == []:
            
            printError("You did not connect module "+self.name+" with other modules.")
        
        action = event.action
        caller = event.caller
        
        if(action == "start"):
            
            if event.params.get("io") is None:
                
                event.params["io"] = list(self.portList.keys())[0]

            self.portList[event.params['io']].portCTRL = event.params['dst']

            self.portList[event.params['io']].createTempBuffer(event.params['src']['lenth'])
                        
            params = copy(event.params)
            params["op"] = "load"
            params['dst'] = copy(event.params['dst'])
            params['dst']['module'] = self 
            params['dst']['addrForTargetData'] = 0
            params['dst']['targetData'] = self.portList[event.params['io']].portReg  
            params['dst']['type'] = 'portReg'
            
            
            self.addStartEvent(self.getModuleFromPort(params["io"]).io, params)
                        
        if(action == "finish"):
            
            if caller == self.getModuleFromPort(self.eventInProgress['load'].params["io"]).io:
            
                params = copy(self.eventInProgress['load'].params)
                #generate an event to save data to dst
                params["op"] = "save"
                params['src'] = copy(self.eventInProgress['load'].params['dst'])
                params['src']['targetData'] = self.portList[event.params['io']].portReg  
                params['src']['addrForTargetData'] = 0

                self.addStartEvent(self.portList[self.eventInProgress['load'].params['io']].portCTRL['module'].io, params)
                
            if caller == self.portList[self.eventInProgress['load'].params['io']].portCTRL['module'].io:

                self.addFinishEvent()
            
    @process
    def save(self,event):

        if not "src" in event.params.keys():
                
            self.printEvent(event)
            
            printError("To load a data, you must specify the data source.")                

        if not "dst" in event.params.keys():
                
            self.printEvent(event)
            
            printError("To load a data, you must specify the data destination.")   

        src = event.params['src']

        dst = event.params['dst']
        
        if dst['lenth'] != src['lenth']:
            
            dst.update({'lenth':src['lenth']})
                                   
        if not isinstance(src,dict):
                    
            self.printEvent(event)
            
            printError("You did not specify the detailed address of "+src.name+" for function simulation.")

            #dst = event.params['dst']

        if not isinstance(dst,dict):
                    
            self.printEvent(event)
            
            printError("You did not specify the detailed address of "+dst.name+" for function simulation.")
            
        action = event.action
        caller = event.caller
        
        #self.printEvent(event,"xxxxxxxxxx")
        
        if(action == "start"):
            
            if event.params.get("io") is None:
                
                event.params["io"] = list(self.portList.keys())[0]

            self.portList[event.params['io']].portCTRL = event.params['src']

            self.portList[event.params['io']].createTempBuffer(event.params['src']['lenth'])
            
            params = copy(event.params)                     
            params["op"] = "load"
            params['dst'] = copy(event.params['dst'])
            params['dst']['module'] = self
            params['dst']['addrForTargetData'] = 0
            params['dst']['targetData'] = self.portList[event.params['io']].portReg             

            self.addStartEvent(self.portList[event.params['io']].portCTRL['module'].io, params)
            
        if(action == "finish"):
        
            if caller == self.portList[self.eventInProgress['save'].params['io']].portCTRL['module'].io:
                          
                
                params = copy(self.eventInProgress['save'].params)
                params["op"] = "save"
                params['src'] = copy(self.eventInProgress['save'].params['src'])
                params['src']['targetData'] = self.portList[self.eventInProgress['save'].params['io']].portReg  
                params['src']['addrForTargetData'] = 0

                #print('srcReg',self.eventInProgress['save'].params['src']['targetData'])        
                self.addStartEvent(self.getModuleFromPort(params["io"]).io, params)
                
            if caller == self.getModuleFromPort(self.eventInProgress['save'].params["io"]).io:
                
                self.addFinishEvent()            
                   
    @process
    def io(self,event):        

        action = event.action
        caller = event.caller
        
        src = event.params["src"] 
        dst = event.params['dst']
        
        if(action == "start"):
            
            #self.printEvent(event)
            #print(self.name)
                        
            if event.params['op'] == "load":
                                
                if not isinstance(src['targetData'],SimObj):
                                            
                    self.processIOFunction(event)
            
                    self.energyInJ += self.readEnergyInJ
                        
                    self.addFinishEvent(self.readLatencyIntick) 
                    
                else:
                    
                    addrForTargetData = src['addrForTargetData']
                    lenth = src['lenth']
                    targetData = src['targetData']
                    self.addStartEvent(targetData.io,{'op':'load',"src":targetData(addrForTargetData,lenth),'dst':dst,'args':event.params['args']})
                    
                
            if event.params['op'] == 'save':
                
                if not isinstance(dst['targetData'],SimObj):
    
                    self.processIOFunction(event)
            
                    self.energyInJ += self.writeEnergyInJ
            
                    self.addFinishEvent(self.writeLatencyIntick)
                    
                else:
                    
                    addrForTargetData = dst['addrForTargetData']
                    lenth = dst['lenth']
                    targetData = dst['targetData']
                    self.addStartEvent(targetData.io,{'op':'save',"dst":targetData(addrForTargetData,lenth),'src':src,'args':event.params['args']})
                    
                    
        if(action == "finish"):
            
            if isinstance(self.eventInProgress['io'].params['src']['targetData'],SimObj):
                                                                            
                if caller == self.eventInProgress['io'].params['src']['targetData'].io:

                    self.addFinishEvent()
            
            if isinstance(self.eventInProgress['io'].params['dst']['targetData'],SimObj):
                              
                   # print(self.eventInProgress['io'].params['dst']['targetData'])
                if caller == self.eventInProgress['io'].params['dst']['targetData'].io:
                                            
                    self.addFinishEvent()                        
                
    
    def processIOFunction(self,event):
        
        if cfg.simulationMode == "Function":        
        
            src = event.params["src"]

            dst = event.params["dst"]
            
            if src['lenth'] + src['addrForTargetData'] > len(src['targetData']):
                
                printError("Trying to load a vector from "+src['module'].name +" to " +dst['module'].name +". The length of the vector is greater than the size of "+src['module'].name +".")
                         
            if src['lenth'] + dst['addrForTargetData'] > len(dst['targetData']):
                
                printError("Trying to load a vector from "+src['module'].name +" to " +dst['module'].name +". The length of the vector is greater than the size of "+dst['module'].name +".")
            
            data = src['targetData'][src['addrForTargetData']: src['lenth'] + src['addrForTargetData']]
                        
            dst['targetData'][dst['addrForTargetData']:dst['lenth'] + dst['addrForTargetData']] = data

        
            
           
                       
