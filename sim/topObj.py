from .simObj import SimObj
from .event import EventQueue

class TopObj(SimObj):
    def __init__(self,name):
        super(TopObj,self).__init__(name)
        self.eventQueue = EventQueue()
        # global_modules is a global dictionary accessiable to all modules  
        self.globalModules = {}

    def simulate(self):
        print("Start simulation ....")
        for module in self.globalModules.values():
            module.startup()

        while(True):
            tick = self.eventQueue.getNextTick()
            print("TICK ",tick)
            if(tick < 0):
                return
            # print("Tick: ",curTick)
            self.eventQueue.setCurTick(tick)
            curEvents = self.eventQueue.getEvents(tick)
            for event in curEvents:
                event.process()
            #remove the finished events from the event queue
            self.eventQueue.removeEvents(tick)
        
        print("Finsh simulation!")