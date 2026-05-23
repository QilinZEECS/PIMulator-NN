"""
Systolic Array Example 0: 1D Linear Systolic Chain
===================================================
Maps a 4-layer deep MLP onto a 1D chain of 4 SubArrays.
Data flows through the chain one stage at a time:

  x → [SA0: W0@x] → [SA1: W1@h0] → [SA2: W2@h1] → [SA3: W3@h2] → y

Each SA reads its input from MEM_0, computes one linear layer, and
writes its output back to the next slot in MEM_0. Execution is
fully sequential (no pipelining for a single input vector).

Hardware:
  MEM_0 (SRAM, 5*256 B = 1280 B) -- scratchpad, 5 slots of 256 elements
    slot 0  [0:256]    -- input x
    slot 1  [256:512]  -- h0 = W0 @ x
    slot 2  [512:768]  -- h1 = W1 @ h0
    slot 3  [768:1024] -- h2 = W2 @ h1
    slot 4  [1024:1280]-- y  = W3 @ h2

  SA0..SA3 (each 256x256) -- one stage per linear layer

Note: in a pipelined systolic array, SA_i would process batch k+1
while SA_{i+1} processes batch k. See mlp/pipeline for that pattern.
"""

from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray

N_STAGES  = 4
VEC_SIZE  = 256


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.MEM_0 = SRAM(sizeInbyte=(N_STAGES + 1) * VEC_SIZE)
        self.bind("MEM_0", "Bus_0")

        for i in range(N_STAGES):
            name = "SA" + str(i)
            self.addModule(SubArray(name, 256, 256))
            self.bind(name, "Bus_0")

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            # Stage 0: load x from slot 0
            self.addStartEvent(self.subModules["SA0"].load,
                               {"src": self.MEM_0(0, VEC_SIZE),
                                "dst": self.subModules["SA0"](0),
                                "args": "SA0 load x"})
            self.printEvent(event)

        if action == "finish":

            for i in range(N_STAGES):
                sa = self.subModules["SA" + str(i)]
                in_slot  = i       # input slot for stage i
                out_slot = i + 1   # output slot for stage i

                if caller == sa.load:
                    self.addStartEvent(sa.compute,
                                       {"args": "SA" + str(i) + " compute W" + str(i) + "@h" + str(i)})
                    self.printEvent(event)

                elif caller == sa.compute:
                    self.addStartEvent(sa.save,
                                       {"src": sa(VEC_SIZE, VEC_SIZE),
                                        "dst": self.MEM_0(out_slot * VEC_SIZE, VEC_SIZE),
                                        "args": "SA" + str(i) + " save h" + str(i + 1)})
                    self.printEvent(event)

                elif caller == sa.save:
                    if i == N_STAGES - 1:
                        # Last stage done
                        self.printEvent(event)
                        self.addFinishEvent()
                    else:
                        # Pass output to next stage
                        next_sa = self.subModules["SA" + str(i + 1)]
                        self.addStartEvent(next_sa.load,
                                           {"src": self.MEM_0(out_slot * VEC_SIZE, VEC_SIZE),
                                            "dst": next_sa(0),
                                            "args": "SA" + str(i + 1) + " load h" + str(i + 1)})
                        self.printEvent(event)
