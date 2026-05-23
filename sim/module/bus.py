from sim.basic.simObj import SimObj
from sim.basic.process import process
from copy import copy
import math


class Bus(SimObj):
    
    def __init__(self,name = "",widthInbyte = 48):
        
        super(Bus,self).__init__(name)

        self.widthInByte = widthInbyte
        
    def buildHW(self):
        
        pass
            
    def route(self):
        
        pass
    
    @process
    def io(self,event):
                        
        action = event.action
        caller = event.caller
        
        src = event.params['src']
        dst = event.params['dst']
        
        if(action == "start"):
            
            if event.params['op'] == 'load':
                
                #self.printEvent(event)
                
                self.addStartEvent(src['module'].io, event.params) 
                
            if event.params['op'] == 'save':
                
                #self.printEvent(event)
                
                self.addStartEvent(dst['module'].io, event.params) 
        
        if(action == "finish"):
            
            if caller == self.eventInProgress['io'].params['src']['module'].io:
                
                lenth = self.eventInProgress['io'].params['src']['lenth']
            
                latency = math.ceil(lenth/self.widthInByte)
            
                self.addFinishEvent(latency)
                
            if caller == self.eventInProgress['io'].params['dst']['module'].io:
                
                lenth = self.eventInProgress['io'].params['dst']['lenth']
            
                latency = math.ceil(lenth/self.widthInByte)
            
                self.addFinishEvent(latency)
                


