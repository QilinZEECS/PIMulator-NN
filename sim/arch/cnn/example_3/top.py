"""
CNN Example 3: Spatial-Parallel CNN (Intra-Layer Parallelism)
==============================================================
Partitions a single convolutional layer's output feature map across
NUM_TILES compute tiles that run in parallel. Each tile handles a
disjoint spatial partition of the output.

Compare with example_0/1/2, which assign one tile per LAYER
(inter-layer parallelism). Here all tiles work on the SAME layer
but on different output rows (intra-layer / spatial parallelism).

Hardware:
  MEM_0 (DRAMBank, NUM_TILES * 2 * PARTITION_SIZE bytes)
    Input partitions:  MEM_0[i*P : (i+1)*P] for tile i
    Output partitions: MEM_0[NUM_TILES*P + i*P : ...] for tile i

  NUM_TILES SubArrays (each 256x256), one per spatial partition

Event flow:
  START: all NUM_TILES SubArrays load their input partition in parallel
  FINISH load_i → compute_i → save_i
  When all NUM_TILES saves complete → addFinishEvent()
"""

from sim.basic import TopObj, process
from sim.module import Bus, SubArray
from sim.module.drambank import DRAMBank


NUM_TILES = 4
PARTITION_SIZE = 256  # elements per spatial partition


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)
        self.finished_tiles = 0

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.MEM_0 = DRAMBank(sizeInbyte=NUM_TILES * PARTITION_SIZE * 2)
        self.bind("MEM_0", "Bus_0")

        for i in range(NUM_TILES):
            name = "SubArray_" + str(i)
            self.addModule(SubArray(name, 256, 256))
            self.bind(name, "Bus_0")

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            # Launch all spatial tiles in parallel
            for i in range(NUM_TILES):
                name = "SubArray_" + str(i)
                self.addStartEvent(
                    self.subModules[name].load,
                    {"src": self.MEM_0(i * PARTITION_SIZE, PARTITION_SIZE),
                     "dst": self.subModules[name](0),
                     "args": "load spatial partition " + str(i)})
            self.printEvent(event)

        if action == "finish":
            for i in range(NUM_TILES):
                name = "SubArray_" + str(i)

                if caller == self.subModules[name].load:
                    # Compute convolution on this partition
                    self.addStartEvent(
                        self.subModules[name].compute,
                        {"args": "convolve partition " + str(i)})
                    self.printEvent(event)

                elif caller == self.subModules[name].compute:
                    # Save output to the corresponding output region in MEM_0
                    out_addr = NUM_TILES * PARTITION_SIZE + i * PARTITION_SIZE
                    self.addStartEvent(
                        self.subModules[name].save,
                        {"src": self.subModules[name](256, 256),
                         "dst": self.MEM_0(out_addr),
                         "args": "save partition " + str(i) + " output"})
                    self.printEvent(event)

                elif caller == self.subModules[name].save:
                    self.finished_tiles += 1
                    self.printEvent(event)
                    if self.finished_tiles == NUM_TILES:
                        self.finished_tiles = 0
                        self.addFinishEvent()
