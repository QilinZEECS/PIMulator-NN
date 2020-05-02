REVISION LOG

Event

--new Args:

    target: record the module which this event should be processed by 
    
    when: when will this event be processed
    
    params: record some params
    
    name: the name of the event

--delete "process" method

SimObj

--new Args:

    caller: record the module which the event under processing is called

--split "build" method to "build" and "buildHW"

--add "setCaller" method

--add "process(event)" method

    this method should be overloaded by any inherent class of SimObj

TopObj

--add "printHW" method

--simulate:
  
    change "event.process()" to "event.target.process(event)"
    
SRAM & MAC & PE & DSA

--process(event)

    1. decide action by event.params["action"]
    2. execute the action
    3. generate a finish event to caller



