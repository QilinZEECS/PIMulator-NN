

from sim.simObj import SimObj

class MemObj(SimObj):
    def __init__(self, name):
        super(MemObj, self).__init__(name)
        self.size = 0
        self.used = 0



if __name__ == "__main__":
    a = MemObj("")

