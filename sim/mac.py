from sim.simObj import SimObj
class MAC(SimObj):
    def __init__(self, name):
        super(MAC, self).__init__(name)
        self.regs = []

    def compute(self, params):
        caller = params["caller"]
        self.addEvent(caller, {"state":"finishCompute@"+self.name}, 7)