import numpy as np


class Port(object):
    
    def __init__(self,name = ""):
        
        self.name = name
        
        self.attribute = None
        
        self.connect = None
        
        self.portReg = None
        
        self.portCTRL = None
        
    def bind(self,port):
        
        assert isinstance(port,Port)
        
        self.connect = port
        
        port.connect = self
        
    def createTempBuffer(self,datalenthInbyte):
        
        assert self.connect is not None
        
        self.portReg = np.zeros([datalenthInbyte])
        
        self.connect.portReg = self.portReg
        
    