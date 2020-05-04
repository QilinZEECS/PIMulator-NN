REVISION LOG

Event

--new Args:

    callfunc: record the function by which this event should be processed 
    
    caller: record the function by which the event is called 
    
    when: when will this event be processed
    
    params: record some params
    
    name: the name of the event

--delete "process" method

callFunc

--action:

----start: called from father module, means the function start, caller is set

----stop: called from any module, means the caller release mannually.

----reset: called from any module, means the caller is release

----finish: called from submodule, means the function is done


Template callFunc:

    def callFunc(self,event):
        action = event.params["action"]
        caller = event.caller
        if(action == "start"): 
            self.caller_callFunc = caller
            self.addEvent(submodule.callFunc,self.callFunc,{"action":"some_action"},latency)
            """
            (for module without any submodules,the submodule.callFunc should be caller, and the some_action should be "finish")
        
            """
        if(action == "reset"):
            self.caller_Func = None
        if(action == "stop"):   
            self.caller_Func = None
        if(action == "finish"):
            """
            only valid for module with submodules
            """
            if caller == self.subModules["module_0"].some_callfunc:
                self.addEvent(caller,self.callFunc_for_module_with_submodules,{"action":"reset"},0)
                do(operations)
                ....
                if check_finished_condition:
                    self.addEvent(self.caller_func,self.callFunc,{"action":"finish"},1)
        
        

