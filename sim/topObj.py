from .simObj import SimObj
from .event import EventQueue
from .process import process

class TopObj(SimObj):
    
    def __init__(self,name = ""):
        super(TopObj,self).__init__(name)

        self.eventQ = EventQueue()
        # global_modules is a global dictionary accessiable to all modules  
        self.globalModules = {self.name:self}
        
    def reportHW(self):
        
        print("----HardWare Configuation----")
        
        self.printHW()
            
        print("-----------------------------")
    
    def reportEnergy(self):

        print("----Energy Results----")
        
        for module in self.subModules.values():
                        
            self.total_energy += module.calculateEnergy()
            
        self.printEnergy()

        print("-----------------------------")
                                  

    def simulate(self):
        print("Start simulation ....")
        
        self.initializeSW()
        
        self.addEvent(self.run,self.run,{"action":"start","args":"System Start."},0)

        while(True):
            tick = self.eventQ.getNextTick()
            if(tick < 0):
                break
            self.eventQ.setCurTick(tick)
            curEvents = self.eventQ.getEvents(tick)
            for event in curEvents:
                #print(event.when,"ns,",event.caller,event.params["action"])
                #if event.caller is not None:
                event.process()
            self.eventQ.removeEvents(tick)
        
        print("Finish simulation!")


    @process
    def run(self,event):
        
        action = event.params["action"]
        caller = event.caller
        if(action == "start"):
            inst = self.instructionQ[0]
            
            self.addStartEvent(self.subModules["Tile-0"].conv,self.run,{"conv_size":4,"rd":self.subModules["Tile-1"]})
            
        if(action == "finish"):
            if caller == self.subModules["Tile-0"].conv:
                self.addStartEvent(self.subModules["Tile-1"].conv,self.run,{"conv_size":4,"rd":self.subModules["Tile-1"]})                       
            if caller == self.subModules["Tile-1"].conv: 
                self.printEvent(event)    