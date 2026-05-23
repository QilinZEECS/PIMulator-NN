"""
MLP Example 6: Two-layer MLP with Residual (Skip) Connection
=============================================================
Architecture:
  MEM_0 (SRAM, 768B)
    [0:256]   input x
    [256:512] intermediate (reused)
    [512:768] output y

  SubArray_0 (256x256) -- first linear layer:  h0 = W0 @ x
  ReLU_0      (256)    -- activation:          h1 = ReLU(h0)
  SubArray_1 (256x256) -- second linear layer: h2 = W1 @ h1
  VPU_0       (256)    -- skip accumulation:   y  = x + h2

Data flow (sequential):
  x loaded → W0@x computed → ReLU → W1@h1 computed
  → skip x loaded into VPU → h2 loaded into VPU → accumulate → write y

Note: in Performance mode, VPU_0 models the cost of reading both
x (skip) and h2 then adding them; the functional result in Function
mode only reflects the last write to VPU_0.dataIn.
"""

from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray
from sim.module.relu import ReLU
from sim.module.vpu import VPU


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.MEM_0 = SRAM(sizeInbyte=768)
        self.bind("MEM_0", "Bus_0")

        self.SubArray_0 = SubArray(256, 256)
        self.bind("SubArray_0", "Bus_0")

        self.ReLU_0 = ReLU(256)
        self.bind("ReLU_0", "Bus_0")

        self.SubArray_1 = SubArray(256, 256)
        self.bind("SubArray_1", "Bus_0")

        self.VPU_0 = VPU("VPU_0", size=256)
        self.bind("VPU_0", "Bus_0")

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            # Step 1: load input x into first linear layer
            self.addStartEvent(self.SubArray_0.load,
                               {"src": self.MEM_0(0, 256),
                                "dst": self.SubArray_0(0),
                                "args": "load x into W0"})
            self.printEvent(event)

        if action == "finish":

            if caller == self.SubArray_0.load:
                # Step 2: compute h0 = W0 @ x
                self.addStartEvent(self.SubArray_0.compute,
                                   {"args": "compute W0 @ x"})
                self.printEvent(event)

            elif caller == self.SubArray_0.compute:
                # Step 3: pass h0 to ReLU
                self.addStartEvent(self.SubArray_0.save,
                                   {"src": self.SubArray_0(256, 256),
                                    "dst": self.ReLU_0(0),
                                    "args": "send h0 to ReLU"})
                self.printEvent(event)

            elif caller == self.SubArray_0.save:
                # Step 4: ReLU activation: h1 = ReLU(h0)
                self.addStartEvent(self.ReLU_0.compute,
                                   {"args": "ReLU activation"})
                self.printEvent(event)

            elif caller == self.ReLU_0.compute:
                # Step 5: load h1 into second linear layer
                self.addStartEvent(self.SubArray_1.load,
                                   {"src": self.ReLU_0(256, 256),
                                    "dst": self.SubArray_1(0),
                                    "args": "load h1 into W1"})
                self.printEvent(event)

            elif caller == self.SubArray_1.load:
                # Step 6: compute h2 = W1 @ h1
                self.addStartEvent(self.SubArray_1.compute,
                                   {"args": "compute W1 @ h1"})
                self.printEvent(event)

            elif caller == self.SubArray_1.compute:
                # Step 7: load skip input x from MEM_0 into VPU accumulator
                self.addStartEvent(self.VPU_0.load,
                                   {"src": self.MEM_0(0, 256),
                                    "dst": self.VPU_0(0),
                                    "args": "load skip x into VPU"})
                self.printEvent(event)

            elif caller == self.VPU_0.load:
                # Step 8: transfer h2 from SubArray_1 into VPU (accumulate)
                self.addStartEvent(self.SubArray_1.save,
                                   {"src": self.SubArray_1(256, 256),
                                    "dst": self.VPU_0(0),
                                    "args": "load h2 into VPU"})
                self.printEvent(event)

            elif caller == self.SubArray_1.save:
                # Step 9: accumulate y = x + h2
                self.addStartEvent(self.VPU_0.compute,
                                   {"args": "accumulate skip + h2"})
                self.printEvent(event)

            elif caller == self.VPU_0.compute:
                # Step 10: write output y to MEM_0
                self.addStartEvent(self.VPU_0.save,
                                   {"src": self.VPU_0(0, 256),
                                    "dst": self.MEM_0(512),
                                    "args": "write output y"})
                self.printEvent(event)

            elif caller == self.VPU_0.save:
                self.printEvent(event)
                self.addFinishEvent()
