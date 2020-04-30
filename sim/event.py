class Event:
    def __init__(self, callBackFunc, callBackParams, when, name = ""):
        """
        Args:
            when: when will this event be processed
            callBackFunc: when processing the event, call this callBackFunc
            callBackParams: dict, a dict of parameters, which are needed by the callBackFunc.
                            example: {"src":"SRAM-0-0","dst":"MAC-0-0","caller":"CTRL-0-0"}
            name: the name of the event
        """
        self.when = when # when will this event be processed
        self.callBackFunc = callBackFunc # the function that processes this event
        self.callBackParams = callBackParams
        self.name = name

    def setWhen(self, when):
        """
        Set the processing time and eventQueue of this event
        """
        self.when = when

    def process(self):
        """
        Call the call_back function to process this event
        """
        if(self.callBackFunc is not None):
            self.callBackFunc(self.callBackParams)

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
        self.queue.pop(tick)
    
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
        when = event.when
        if(when in self.queue.keys()):
            self.queue[when].append(event)
        else:
            self.queue[when] = [event]

    def removeEvent(self, event):
        """
        * Delete the event
        """
        when = event.when
        if(when in self.queue.keys()):
            if(event in self.queue[when]):
                self.queue[when].remove(event)
    
    def reschedule(self, even, newWhen):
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
