from sim import SimObj
from sim import MAC
from sim import SRAM
class PE(SimObj):
    def __init__(self, name):
        super(PE, self).__init__(name)
        # record whether the PE has finished.
        self.finished = False
        # record how many bytes have been read from SRAM to MAC.
        self.readBytes = 0

    def getSRAM(self, SRAMid):
        sramName = "-".join([self.name.replace("PE","SRAM"),str(SRAMid)])
        return self.subModules[sramName]

    def getMAC(self, MACid):
        macName = "-".join([self.name.replace("PE","MAC"),str(MACid)])
        return self.subModules[macName]

    def build(self):
        # add MAC
        macName = "-".join([self.name.replace("PE","MAC"),str(0)])
        self.addModule(MAC(macName))             
        # add SRAM
        sramName = "-".join([self.name.replace("PE","SRAM"),str(0)])
        self.addModule(SRAM(sramName))
        # build subModules
        for module in self.subModules.values():
            module.build()

    def conv(self, params):
        """
        * The conv function (dataflow) of the PE
        Args:
            params: {"state":action@callerModule}
            action in ["start", "finishRead","finishCompute"]
        """
        state = params['state']
        action, moduleName = state.split("@")

        if(action == "start"):
            #start the conv dataflow, we first read some data to MAC.
            mac = self.getMAC(0)
            sram = self.getSRAM(0)
            self.addEvent(sram.read,{"caller":self.conv,"dst":mac.regs},1)

        if(action == "finishRead"):
            # If the MAC finishes the reading of 64bytes, check whether it can start computing.
            self.readBytes += 64
            mac = self.getMAC(0)
            if(self.readBytes != 512):
                sram = self.getSRAM(0)
                # Read more data
                self.addEvent(sram.read,{"caller":self.conv,"dst":mac.regs},1)
            else:
                # stat computing
                self.addEvent(mac.compute,{"caller":self.conv},1)
                
        elif(action == "finishCompute"):
            # If the MAC finishes, ask the accelerator to check whether the whole computing has finished.
            self.finished = True
            AccName = "SimpleAcc"
            Acc = self.globalModules[AccName]
            self.addEvent(Acc.checkFinish, {}, 1)

