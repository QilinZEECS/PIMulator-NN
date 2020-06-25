
class ISA:
    def __init__(self,op, module, params):
        """
        Args:
            target: record the module by which this event should be processed 
            when: when will this event be processed
            params: record some params
            name: the name of the event
        """
        self.op = op
        self.module = module
        self.params = params

    
    
            
