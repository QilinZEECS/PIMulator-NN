
class Port(object):
    
    def __init__(self,name = ""):
        
        self.name = name
        
        self.attribute = None
        
        self.connect = None
        
    def bind(self,port):
        
        assert isinstance(port,Port)
        
        self.connect = port
        
        port.connect = self
        
    