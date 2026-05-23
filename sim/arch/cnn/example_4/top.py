"""
CNN Example 4: Double-Buffered CNN (Ping-Pong Prefetch)
========================================================
Hides memory latency behind compute by ping-ponging between two input
buffers: while the SubArray computes on data in IBUF_A, a DMA engine
simultaneously prefetches the next tile into IBUF_B, and vice versa.

Hardware:
  DRAM   (DRAMBank, N_TILES*TILE_SIZE B) -- main memory (all input tiles)
  IBUF_A (SRAM, TILE_SIZE B)             -- ping buffer
  IBUF_B (SRAM, TILE_SIZE B)             -- pong buffer
  OBUF   (SRAM, N_TILES*TILE_SIZE B)     -- output results
  SA     (256x256)                        -- single compute SubArray

Buffer assignment: tile k → IBUF_A if k is even, IBUF_B if k is odd.

Phase timeline (D=DMA, L/C/S=SA load/compute/save):
  phase 0:  D(tile 0→A)                                     [startup]
  phase 1:  D(tile 1→B)  ||  L-C-S(tile 0 from A)          [overlap]
  phase 2:  D(tile 2→A)  ||  L-C-S(tile 1 from B)          [overlap]
  phase 3:  D(tile 3→B)  ||  L-C-S(tile 2 from A)          [overlap]
  phase 4:               ||  L-C-S(tile 3 from B)           [drain]

Each phase advances only when BOTH DMA and compute (if present) finish.
This is a barrier synchronization at phase boundaries.
"""

from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray
from sim.module.drambank import DRAMBank

N_TILES   = 4
TILE_SIZE = 256


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)
        self._phase         = 0   # current phase index (0..N_TILES)
        self._phase_ops_left = 0  # ops still in flight this phase
        self._comp_tile     = -1  # tile being computed this phase

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.DRAM = DRAMBank(sizeInbyte=N_TILES * TILE_SIZE)
        self.bind("DRAM", "Bus_0")

        self.IBUF_A = SRAM(sizeInbyte=TILE_SIZE)
        self.bind("IBUF_A", "Bus_0")

        self.IBUF_B = SRAM(sizeInbyte=TILE_SIZE)
        self.bind("IBUF_B", "Bus_0")

        self.OBUF = SRAM(sizeInbyte=N_TILES * TILE_SIZE)
        self.bind("OBUF", "Bus_0")

        self.SA = SubArray(256, 256)
        self.bind("SA", "Bus_0")

    def _ibuf(self, tile_idx):
        return self.IBUF_A if tile_idx % 2 == 0 else self.IBUF_B

    def _start_phase(self, phase):
        self._phase = phase
        ops = 0

        # DMA: prefetch tile `phase` (if more tiles remain)
        if phase < N_TILES:
            dma_tile = phase
            ibuf = self._ibuf(dma_tile)
            self.addStartEvent(self.DRAM.io,
                               {"src": self.DRAM(dma_tile * TILE_SIZE, TILE_SIZE),
                                "dst": ibuf(0, TILE_SIZE),
                                "op": "load",
                                "args": "DMA tile " + str(dma_tile) + " → " + ibuf.name})
            ops += 1

        # Compute: process tile `phase - 1` from its buffer (if not startup)
        if phase > 0:
            comp_tile = phase - 1
            self._comp_tile = comp_tile
            ibuf = self._ibuf(comp_tile)
            self.addStartEvent(self.SA.load,
                               {"src": ibuf(0, TILE_SIZE),
                                "dst": self.SA(0),
                                "args": "SA load tile " + str(comp_tile) + " from " + ibuf.name})
            ops += 1

        self._phase_ops_left = ops

    def _check_phase_done(self):
        self._phase_ops_left -= 1
        if self._phase_ops_left == 0:
            next_phase = self._phase + 1
            if next_phase <= N_TILES:
                self._start_phase(next_phase)
            else:
                self.addFinishEvent()

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            self._start_phase(0)
            self.printEvent(event)

        if action == "finish":

            if caller == self.DRAM.io:
                # DMA leg of this phase completed
                self.printEvent(event)
                self._check_phase_done()

            elif caller == self.SA.load:
                self.addStartEvent(self.SA.compute,
                                   {"args": "SA compute tile " + str(self._comp_tile)})
                self.printEvent(event)

            elif caller == self.SA.compute:
                self.addStartEvent(self.SA.save,
                                   {"src": self.SA(TILE_SIZE, TILE_SIZE),
                                    "dst": self.OBUF(self._comp_tile * TILE_SIZE, TILE_SIZE),
                                    "args": "SA save tile " + str(self._comp_tile) + " → OBUF"})
                self.printEvent(event)

            elif caller == self.SA.save:
                # Compute leg of this phase completed
                self.printEvent(event)
                self._check_phase_done()
