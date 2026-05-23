"""
Tiled GEMM: Parallel Output-Stationary Row-Tiled GEMM
======================================================
Computes y = A @ x where A is a 1024×256 matrix, partitioned into
N_TILES row tiles of 256 rows each. Each tile is mapped to a separate
SubArray that runs in parallel with the others.

  A = [A0; A1; A2; A3]   (1024×256, split by rows into 4 tiles of 256×256)
  y = [y0; y1; y2; y3]   (1024-element output)

  SA_i computes y_i = A_i @ x   (i = 0..3, all in parallel)

Hardware:
  IBUF  (SRAM, 256 B)           -- shared input vector x (broadcast)
  OBUF  (SRAM, N_TILES*256 B)   -- output y = [y0; y1; y2; y3]
  SA_0..SA_3  (each 256x256)    -- one tile per SubArray (A_i stored as weights)

All four SubArrays load x simultaneously, compute their tile, and save
their partial result to a disjoint partition of OBUF. The simulation
finishes when all N_TILES saves complete.

Compare with mlp/example_1 (parallel 1-layer MLP) and cnn/example_3
(spatial parallelism). This pattern is tiled by the output rows of a
single large matmul rather than by spatial feature map partitions.
"""

from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray

N_TILES  = 4
VEC_SIZE = 256


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)
        self._tiles_saved = 0  # number of tiles that have completed save

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.IBUF = SRAM(sizeInbyte=VEC_SIZE)
        self.bind("IBUF", "Bus_0")

        self.OBUF = SRAM(sizeInbyte=N_TILES * VEC_SIZE)
        self.bind("OBUF", "Bus_0")

        for i in range(N_TILES):
            name = "SA_" + str(i)
            self.addModule(SubArray(name, 256, 256))
            self.bind(name, "Bus_0")

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            # Broadcast x to all tiles simultaneously
            for i in range(N_TILES):
                sa = self.subModules["SA_" + str(i)]
                self.addStartEvent(sa.load,
                                   {"src": self.IBUF(0, VEC_SIZE),
                                    "dst": sa(0),
                                    "args": "SA_" + str(i) + " load x"})
            self.printEvent(event)

        if action == "finish":
            for i in range(N_TILES):
                sa = self.subModules["SA_" + str(i)]

                if caller == sa.load:
                    self.addStartEvent(sa.compute,
                                       {"args": "SA_" + str(i) + " compute A" + str(i) + "@x"})
                    self.printEvent(event)

                elif caller == sa.compute:
                    self.addStartEvent(sa.save,
                                       {"src": sa(VEC_SIZE, VEC_SIZE),
                                        "dst": self.OBUF(i * VEC_SIZE, VEC_SIZE),
                                        "args": "SA_" + str(i) + " save y" + str(i)})
                    self.printEvent(event)

                elif caller == sa.save:
                    self._tiles_saved += 1
                    self.printEvent(event)
                    if self._tiles_saved == N_TILES:
                        self._tiles_saved = 0
                        self.addFinishEvent()
