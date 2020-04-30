from sim import TopObj
from examples.pe import PE
from sim import EventQueue
class SimpleAcc(TopObj):
    """
    This simple accelerator has 2 PEs, each having a SRAM and a MAC
    MAC reads 512 bytes from SRAM and then computes.
    When the two PEs finish their operations, the simulation finishes.
    """
    def __init__(self, name):
        super(SimpleAcc,self).__init__(name)

    def build(self):
        # add 2 PEs
        self.addModule(PE("PE-0"))
        self.addModule(PE("PE-1"))
        # build the subModules
        for module in self.subModules.values():
            module.build()
        # we also add top module to the global module
        self.globalModules[self.name] = self

    def checkFinish(self, params):
        """
        * Check whether the computing has finished
        """
        PE0 = self.subModules["PE-0"]
        PE1 = self.subModules["PE-1"]
        
        if(PE0.finished and PE1.finished):
            print("Finish !")

    def startup(self):
        # start the first event(s)

        PE0 = self.subModules["PE-0"]
        PE1 = self.subModules["PE-1"]

        self.addEvent(PE0.conv,{"state":"start@Acc"},1)
        self.addEvent(PE1.conv,{"state":"start@Acc"},1)
