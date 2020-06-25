
class CallFunc:
    def __init__(self,name = ""):
        
        self.name = name
        
        self.caller = None

        
    def __call__(self,event):
        
        action = event.params["action"]
        
        caller = event.caller
        
        if(action == "start"):
            
            self.caller = caller
            
            self.start(caller)
            
        elif(action == "finish"):
            
            self.finish(caller)
            
        else:
            
            self.other(caller)
            


    def addEvent(self,callfunc,params):
        
        

        
    def start(self,caller):
        
        pass
    
    def finish(self,caller):
        
        pass
    
    def other(self,caller):
        
        pass
    
            
