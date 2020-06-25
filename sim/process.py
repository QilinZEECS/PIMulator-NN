from functools import wraps
from copy import copy

def process(func):
    @wraps(func)
    def decorator(*args, **kwargs):
        module = args[0]
        event = args[1]
        action = event.params["action"]
            
        if not func.__name__ in module.eventInProgress:
                                
            module.eventInProgress[func.__name__] = None
            
        if(action == "start"):
                           
            if module.eventInProgress[func.__name__] is not None:
                                  
                module.delayEvent(event,1)
                
                return
                
            else:
                        
                module.eventInProgress[func.__name__] = event
            
        if(action == "finish"):
            
            params = copy(event.params)
                            
            module.addStopEvent(event.caller, func, params)
            
        if(action == "stop"):
            
            module.eventInProgress[func.__name__] = None
            
                
        func(*args, **kwargs)

    return decorator