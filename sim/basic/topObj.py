from .simObj import SimObj
from .event import EventQueue
from sim.utils.print import printLogo, printError
from sim.utils.format import formatLatency
import sim.utils.check
from matplotlib import pyplot as plt 
import sim.config as cfg

import numpy as np

class TopObj(SimObj):
    
    def __init__(self,name = ""):
        super(TopObj,self).__init__(name)

        self.eventQ = EventQueue()
        # global_modules is a global dictionary accessiable to all modules 
        
        self.globalModules = {self.name:self}
        
        self.POWERTRACE = [[],[]]
        
        
    def reportHW(self):
        
        print("----HardWare Configuation----")
        
        self.printHW()
            
        print("-----------------------------")

    def reportResults(self):
        
        self.reportLatency()
        self.reportEnergy()
        self.reportArea()
        
    
    def reportEnergy(self,module = None):

        printLogo("-------Energy Results-------")
        
        if module is None:
            
            module = self
 
        module.ENERGY = module.energyInJ
    
        for submodule in module.subModules.values():
                        
            module.ENERGY += submodule.calculateEnergy()
                            
        module.printEnergy(-1)
                    
        #printLogo("-----------------------------")

    def reportArea(self,module = None):
        
        
        printLogo("-------Area Results-------")
                
        if module is None:
            
            module = self

        module.AREA = module.areaInm2
                
        for submodule in module.subModules.values():
                        
            module.AREA += submodule.calculateArea()
            
        module.printArea(-1)
            
        #printLogo("-----------------------------")
                                  

    def reportLatency(self,module = None):

        printLogo("-------Latency Results-------")
        
        str_ = formatLatency(self.latencyIntick)
                
        print("            Total processing latency: "+ str_)
        
        self.printLatency(-1)       
                
        #printLogo("-----------------------------")


    def build(self):
        
        printLogo("Start to build "+self.name + "...")
        
        self.buildHW()
        
        if len(self.subModules) != 0:
           
            for module in self.subModules.values():
            
                module.build() 

    def reportPowerTrace(self):
        
         
        energy = self.POWERTRACE[0]
        tick = self.POWERTRACE[1]

        power = []
        time  = []

        for i in range(len(energy)-1):
                
            timeStep = (tick[i+1]-tick[i])*1e-9
    
            time.append(tick[i+1]*1e-9)
            power.append((energy[i+1]-energy[i])/timeStep)
    
        y = np.array(power)
        x = np.array(time)

        plt.title("Power Trace") 
        plt.xlabel("Time (s)") 
        plt.ylabel("Power (W)") 
        plt.plot(x,y) 
        plt.show()
        
    def tracePower(self,tick):
        
        self.TEMPENERGY = self.energyInJ
        
        for submodule in self.subModules.values():
                        
            self.TEMPENERGY += submodule.tracePower()
                        
            
        self.POWERTRACE[0].append(self.TEMPENERGY)
        self.POWERTRACE[1].append(tick)


    def simulate(self):
        
        printLogo("Start simulation....")
                
        self.addEvent("start",self.run,self.run,self,{"args":"to boost system."},0)
        
        powerTraceTick = 0

        while(True):
            tick = self.eventQ.getNextTick()
            
            if(tick < 0):
                printError("Simulation stops abnormally. The eventQueue is empty, but the simulation is running.")
                return
                        
            else:
                self.latencyIntick = tick
                
            
                
            self.eventQ.setCurTick(tick)
            curEvents = self.eventQ.getEvents(tick)
            for event in curEvents:

                event.process()
            
                if event.callfunc == self.run and event.action == 'stop':
                    
                    printLogo("Finish simulation!")
                    
                    return
                                               
                
                #print(event.callmodule.name, event.callfunc)     
            self.eventQ.removeEvents(tick)
            #print(tick, self.eventQ.queue)        

            if tick >= powerTraceTick:
                    
                self.tracePower(tick)
                powerTraceTick += cfg.powerTraceStep

