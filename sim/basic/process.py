from functools import wraps
from copy import copy


def process(func):
    @wraps(func)
    def decorator(*args, **kwargs):

        module = args[0]
        event = args[1]
        action = event.action
                        
        module.processCalling = getattr(module, func.__name__)
         

        if not func.__name__ in module.eventInProgress:
                                
            module.eventInProgress[func.__name__] = None
            
        if not func.__name__ in module.processTimeIntick:
                                
            module.processTimeIntick[func.__name__] = 0
            
        if(action == "start"):
                           
            if module.eventInProgress[func.__name__] is not None:
                                  
                module.delayEvent(event,1)
                
                return
                
            else:
                
                #eventNew = event.copy()
                module.addReceivedEvent(event)
                                       
                module.eventInProgress[func.__name__] = event
                
            
        if(action == "finish"):
                        
            params = copy(event.params)
            
            module.addStopEvent(event.caller, params)

        if(action == "stop"):
            
            module.processTimeIntick[func.__name__] += event.when - module.eventInProgress[func.__name__].when
            
            module.eventInProgress[func.__name__] = None
            
        #print(module.processCalling)            
                 
        func(*args, **kwargs)
        
        #print(module.processCalling)
        module.processCalling = None


    return decorator


