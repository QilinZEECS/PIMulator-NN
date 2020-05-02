

from .simObj import SimObj
from .event import EventQueue

class TopObj(SimObj):
    
    def __init__(self,name = ""):
        super(TopObj,self).__init__(name)

        self.eventQ = EventQueue()
        # global_modules is a global dictionary accessiable to all modules  
        self.globalModules = {self.name:self}
        
    def printHW(self):
        
        print("----HardWare Configuation----")
        
        for module in self.globalModules.values():
            lenth = len(module.name.split("/"))
            strs = ""
            for i in range(lenth-1):
                strs += ""
            strs += module.name
            print(strs)
            
        print("-----------------------------")
            

    def startup(self):
        
        raise NotImplementedError
            

    def simulate(self):
        print("Start simulation ....")
        
        self.startup()

        while(True):
            tick = self.eventQ.getNextTick()
            if(tick < 0):
                break
            self.eventQ.setCurTick(tick)
            curEvents = self.eventQ.getEvents(tick)
            for event in curEvents:
                event.target.process(event)
                print(event.when,"ns,",event.params["caller"].name,event.params["action"])
            self.eventQ.removeEvents(tick)
        
        print("Finish simulation!")

