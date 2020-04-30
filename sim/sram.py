from sim.memObj import MemObj

class SRAM(MemObj):
    def __init__(self,name):
        super(SRAM,self).__init__(name)

    def read(self,params):
        caller = params["caller"]
        dst = params["dst"]
        # do some write to dst
        self.addEvent(caller,{"state":"finishRead@"+self.name},2)

    def write(self,params):
        caller = params["caller"]
        self.addEvent(caller,{},2)