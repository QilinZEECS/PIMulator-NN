

from sim.simObj import SimObj

class MemObj(SimObj):
    def __init__(self, name):
        super(MemObj, self).__init__(name)
        self.size = 0
        self.used = 0

    def read(self, params):
        raise NotImplementedError

    def write(self, params):
        raise NotImplementedError


if __name__ == "__main__":
    a = MemObj("")

