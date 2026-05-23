"""
MLP Pipeline: 2-Stage Pipelined MLP
=====================================
Computes y_i = W1 @ (W0 @ x_i) for N_BATCHES independent input vectors,
pipelining stage-0 (SA0: W0@x) and stage-1 (SA1: W1@h) so that while
SA1 processes batch k, SA0 simultaneously processes batch k+1.

Hardware:
  IBUF (SRAM, N_BATCHES*256 B) -- input vectors x_0..x_{N-1}
  PIPE (SRAM, N_BATCHES*256 B) -- intermediate h_i between SA0 and SA1
  OBUF (SRAM, N_BATCHES*256 B) -- outputs y_0..y_{N-1}
  SA0  (256x256)                -- stage-0 linear layer: h_i = W0 @ x_i
  SA1  (256x256)                -- stage-1 linear layer: y_i = W1 @ h_i

Pipeline timing (L=load, C=compute, S=save):

  batch:   |  0  |  1  |  2  |  3  |
  SA0:     |L-C-S|L-C-S|L-C-S|L-C-S|
  SA1:           |L-C-S|L-C-S|L-C-S|L-C-S|
                 ^-- SA0 and SA1 overlap (pipeline fill after batch 0)

SA0.save(k) triggers two events in parallel:
  1. SA1.load(k)          -- consume batch k at stage 1
  2. SA0.load(k+1)        -- prefetch batch k+1 at stage 0
This overlap is the core of the pipeline benefit.
"""

from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray

N_BATCHES = 4
VEC_SIZE  = 256


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)
        self._s0_next  = 0    # next batch index to assign to SA0
        self._s0_cur   = -1  # batch SA0 is currently processing
        self._s1_queue = []  # batch indices saved by SA0 and ready for SA1
        self._s1_busy  = False
        self._s1_cur   = -1  # batch SA1 is currently processing
        self._s1_done  = 0   # batches SA1 has completed

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.IBUF = SRAM(sizeInbyte=N_BATCHES * VEC_SIZE)
        self.bind("IBUF", "Bus_0")

        self.PIPE = SRAM(sizeInbyte=N_BATCHES * VEC_SIZE)
        self.bind("PIPE", "Bus_0")

        self.OBUF = SRAM(sizeInbyte=N_BATCHES * VEC_SIZE)
        self.bind("OBUF", "Bus_0")

        self.SA0 = SubArray(256, 256)
        self.bind("SA0", "Bus_0")

        self.SA1 = SubArray(256, 256)
        self.bind("SA1", "Bus_0")

    def _start_sa0(self, batch):
        self._s0_cur = batch
        self.addStartEvent(self.SA0.load,
                           {"src": self.IBUF(batch * VEC_SIZE, VEC_SIZE),
                            "dst": self.SA0(0),
                            "args": "s0 load x[" + str(batch) + "]"})

    def _start_s1_if_ready(self):
        if self._s1_queue and not self._s1_busy:
            batch = self._s1_queue.pop(0)
            self._s1_cur = batch
            self._s1_busy = True
            self.addStartEvent(self.SA1.load,
                               {"src": self.PIPE(batch * VEC_SIZE, VEC_SIZE),
                                "dst": self.SA1(0),
                                "args": "s1 load h[" + str(batch) + "]"})

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            self._start_sa0(self._s0_next)
            self._s0_next += 1
            self.printEvent(event)

        if action == "finish":

            # --- Stage 0 ---
            if caller == self.SA0.load:
                self.addStartEvent(self.SA0.compute,
                                   {"args": "s0 compute W0@x[" + str(self._s0_cur) + "]"})
                self.printEvent(event)

            elif caller == self.SA0.compute:
                self.addStartEvent(self.SA0.save,
                                   {"src": self.SA0(VEC_SIZE, VEC_SIZE),
                                    "dst": self.PIPE(self._s0_cur * VEC_SIZE, VEC_SIZE),
                                    "args": "s0 save h[" + str(self._s0_cur) + "]"})
                self.printEvent(event)

            elif caller == self.SA0.save:
                # Enqueue batch for SA1, and immediately start next SA0 batch.
                # This creates the pipeline overlap.
                self._s1_queue.append(self._s0_cur)
                self._start_s1_if_ready()
                if self._s0_next < N_BATCHES:
                    self._start_sa0(self._s0_next)
                    self._s0_next += 1
                self.printEvent(event)

            # --- Stage 1 ---
            elif caller == self.SA1.load:
                self.addStartEvent(self.SA1.compute,
                                   {"args": "s1 compute W1@h[" + str(self._s1_cur) + "]"})
                self.printEvent(event)

            elif caller == self.SA1.compute:
                self.addStartEvent(self.SA1.save,
                                   {"src": self.SA1(VEC_SIZE, VEC_SIZE),
                                    "dst": self.OBUF(self._s1_cur * VEC_SIZE, VEC_SIZE),
                                    "args": "s1 save y[" + str(self._s1_cur) + "]"})
                self.printEvent(event)

            elif caller == self.SA1.save:
                self._s1_done += 1
                self._s1_busy = False
                self.printEvent(event)
                if self._s1_done == N_BATCHES:
                    self.addFinishEvent()
                else:
                    self._start_s1_if_ready()
