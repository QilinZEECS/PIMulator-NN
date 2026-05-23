
class Event:
    def __init__(self,callfunc, caller,callmodule, params, when, name = ""):
        """
        Args:
            target: record the module by which this event should be processed 
            when: when will this event be processed
            params: record some params
            name: the name of the event
        """
        self.when = when # when will this event be processed
        self.callfunc = callfunc # the module that processes this event
        self.caller = caller
        self.callmodule = callmodule
        self.params = params # {"action":"xx","otherparams":xxx}
        self.name = name
        self.action = None
        self.args = ""

    def setWhen(self, when):
        """
        Set the processing time and eventQueue of this event
        """
        self.when = when
    
    def copy(self):
        
        when = self.when # when will this event be processed
        callfunc = self.callfunc # the module that processes this event
        caller = self.caller
        callmodule = self.callmodule
        params = self.params
             
        name = self.name  
        action = self.action
        newEvent = Event(callfunc, caller,callmodule, params, when, name)
        newEvent.setAction(action)
        
        return newEvent
    
    def setArgs(self,args):
        
        self.args = args
    
    def setAction(self,action):
        
        #self.params['action'] = action
        self.action = action
    
    def process(self):
        
        #print(self.callmodule.name,self.callfunc.__name__, self.action)
        #print(id(self.callfunc))
        #print(self.callfunc)
        self.callfunc(self)

class EventQueue:
    """
    * Since it is an event-driven simulator, the EventQueue is the key componet that 
    * manages all the events.
    """
    def __init__(self):
        # the global time
        self.curTick = 0
        # the eventQueue is a dict, in which the keys are the time, and values are list of evets.
        self.queue = {}
    
    def removeEvents(self, tick):
        """
        * Remove the events list at 'tick' clock
        Args:
            tick: the time of the events
        """
        #print(self.queue,"before pop")
        self.queue.pop(tick)
        #print(self.queue,"after pop")    
    def getEvents(self, tick):
        """
        * Get the events list at 'tick' clock
        Args:
            tick: the time of the wanted events
        Returns:
            list: a list of the wanted events
        """
        if(tick in self.queue.keys()):
            return self.queue[tick]
        else:
            return []

    def addEvent(self, event):
        """
        * add the event to the eventQueue
        """
        #print(self.queue,"before add")
        when = event.when
        if(when in self.queue.keys()):
            self.queue[when].append(event)
        else:
            self.queue[when] = [event]
        #print(self.queue,"after add")

    def removeEvent(self, event):
        """
        * Delete the event
        """
        when = event.when
        if(when in self.queue.keys()):
            if(event in self.queue[when]):
                self.queue[when].remove(event)
    
    def reschedule(self, event, newWhen):
        """
        * Reschedule the event to a new time to process
        """
        raise NotImplementedError
    
    def getNextTick(self):
        """
        * get the next tick that some events need to be processed
        Args:
            No args
        Returns:
            -1: if no events
            nextTick: the next time that some events are going to be processed
        """
        if(self.empty()):
            return -1

        # sort the ticks
        return sorted(self.queue.keys())[0]
    
    def setCurTick(self, tick):
        self.curTick = tick
    
    def getCurTick(self):
        return self.curTick
    
    def empty(self):
        return len(self.queue) == 0


    
    
    
    
    
    
    
    
            
