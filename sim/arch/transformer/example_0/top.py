"""
Transformer Example 0: Single-Head Self-Attention Block
========================================================
Models the key operations in one transformer attention head for a
single input token (batch=1, seq_len=1, embed_dim=256).

Hardware:
  MEM_0  (SRAM, 2048B) -- main scratchpad
    [0:256]    input x
    [256:512]  Q = Wq @ x
    [512:768]  K = Wk @ x
    [768:1024] V = Wv @ x
    [1024:1280] attention scores (pre-softmax)
    [1280:1536] context vector
    [1536:1792] output y = Wo @ context

  SA_Q (256x256) -- query projection:   Q = Wq @ x
  SA_K (256x256) -- key projection:     K = Wk @ x
  SA_V (256x256) -- value projection:   V = Wv @ x
  SA_A (256x256) -- attention scores:   A = Q @ K^T  (K stored as weights)
  VPU_S (256)    -- softmax:            alpha = softmax(A)
  SA_C (256x256) -- context:            c = alpha @ V  (V stored as weights)
  SA_O (256x256) -- output projection:  y = Wo @ c

Data flow (sequential for clarity; Q/K/V could be pipelined):
  x → Q proj → K proj → V proj → attention score → softmax
  → context → output proj → y
"""

from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray
from sim.module.vpu import VPU


class Top(TopObj):

    def __init__(self, name="Top"):
        super(Top, self).__init__(name)

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")

        self.MEM_0 = SRAM(sizeInbyte=2048)
        self.bind("MEM_0", "Bus_0")

        # Q, K, V projection SubArrays
        self.SA_Q = SubArray(256, 256)
        self.bind("SA_Q", "Bus_0")

        self.SA_K = SubArray(256, 256)
        self.bind("SA_K", "Bus_0")

        self.SA_V = SubArray(256, 256)
        self.bind("SA_V", "Bus_0")

        # Attention score SubArray (Q @ K^T, K stored as weights)
        self.SA_A = SubArray(256, 256)
        self.bind("SA_A", "Bus_0")

        # Softmax VPU
        self.VPU_S = VPU("VPU_S", size=256)
        self.bind("VPU_S", "Bus_0")

        # Context SubArray (alpha @ V, V stored as weights)
        self.SA_C = SubArray(256, 256)
        self.bind("SA_C", "Bus_0")

        # Output projection SubArray
        self.SA_O = SubArray(256, 256)
        self.bind("SA_O", "Bus_0")

    @process
    def run(self, event):
        action = event.action
        caller = event.caller

        if action == "start":
            # Step 1: Q projection — load x, compute Q = Wq @ x
            self.addStartEvent(self.SA_Q.load,
                               {"src": self.MEM_0(0, 256),
                                "dst": self.SA_Q(0),
                                "args": "load x for Q projection"})
            self.printEvent(event)

        if action == "finish":

            # --- Q projection ---
            if caller == self.SA_Q.load:
                self.addStartEvent(self.SA_Q.compute,
                                   {"args": "compute Q = Wq @ x"})
                self.printEvent(event)

            elif caller == self.SA_Q.compute:
                self.addStartEvent(self.SA_Q.save,
                                   {"src": self.SA_Q(256, 256),
                                    "dst": self.MEM_0(256),
                                    "args": "save Q to MEM_0[256]"})
                self.printEvent(event)

            elif caller == self.SA_Q.save:
                # Step 2: K projection
                self.addStartEvent(self.SA_K.load,
                                   {"src": self.MEM_0(0, 256),
                                    "dst": self.SA_K(0),
                                    "args": "load x for K projection"})
                self.printEvent(event)

            # --- K projection ---
            elif caller == self.SA_K.load:
                self.addStartEvent(self.SA_K.compute,
                                   {"args": "compute K = Wk @ x"})
                self.printEvent(event)

            elif caller == self.SA_K.compute:
                self.addStartEvent(self.SA_K.save,
                                   {"src": self.SA_K(256, 256),
                                    "dst": self.MEM_0(512),
                                    "args": "save K to MEM_0[512]"})
                self.printEvent(event)

            elif caller == self.SA_K.save:
                # Step 3: V projection
                self.addStartEvent(self.SA_V.load,
                                   {"src": self.MEM_0(0, 256),
                                    "dst": self.SA_V(0),
                                    "args": "load x for V projection"})
                self.printEvent(event)

            # --- V projection ---
            elif caller == self.SA_V.load:
                self.addStartEvent(self.SA_V.compute,
                                   {"args": "compute V = Wv @ x"})
                self.printEvent(event)

            elif caller == self.SA_V.compute:
                self.addStartEvent(self.SA_V.save,
                                   {"src": self.SA_V(256, 256),
                                    "dst": self.MEM_0(768),
                                    "args": "save V to MEM_0[768]"})
                self.printEvent(event)

            elif caller == self.SA_V.save:
                # Step 4: attention scores — load Q, compute A = Q @ K^T
                # K is stored as weights inside SA_A
                self.addStartEvent(self.SA_A.load,
                                   {"src": self.MEM_0(256, 256),
                                    "dst": self.SA_A(0),
                                    "args": "load Q for attention score"})
                self.printEvent(event)

            # --- Attention score ---
            elif caller == self.SA_A.load:
                self.addStartEvent(self.SA_A.compute,
                                   {"args": "compute A = Q @ K^T"})
                self.printEvent(event)

            elif caller == self.SA_A.compute:
                self.addStartEvent(self.SA_A.save,
                                   {"src": self.SA_A(256, 256),
                                    "dst": self.MEM_0(1024),
                                    "args": "save scores to MEM_0[1024]"})
                self.printEvent(event)

            elif caller == self.SA_A.save:
                # Step 5: softmax — load scores into VPU and compute
                self.addStartEvent(self.VPU_S.load,
                                   {"src": self.MEM_0(1024, 256),
                                    "dst": self.VPU_S(0),
                                    "args": "load scores for softmax"})
                self.printEvent(event)

            # --- Softmax ---
            elif caller == self.VPU_S.load:
                self.addStartEvent(self.VPU_S.compute,
                                   {"args": "compute softmax(A)"})
                self.printEvent(event)

            elif caller == self.VPU_S.compute:
                self.addStartEvent(self.VPU_S.save,
                                   {"src": self.VPU_S(0, 256),
                                    "dst": self.MEM_0(1024),
                                    "args": "save softmax weights to MEM_0[1024]"})
                self.printEvent(event)

            elif caller == self.VPU_S.save:
                # Step 6: context — load attention weights, compute c = alpha @ V
                # V is stored as weights inside SA_C
                self.addStartEvent(self.SA_C.load,
                                   {"src": self.MEM_0(1024, 256),
                                    "dst": self.SA_C(0),
                                    "args": "load alpha for context"})
                self.printEvent(event)

            # --- Context ---
            elif caller == self.SA_C.load:
                self.addStartEvent(self.SA_C.compute,
                                   {"args": "compute c = alpha @ V"})
                self.printEvent(event)

            elif caller == self.SA_C.compute:
                self.addStartEvent(self.SA_C.save,
                                   {"src": self.SA_C(256, 256),
                                    "dst": self.MEM_0(1280),
                                    "args": "save context to MEM_0[1280]"})
                self.printEvent(event)

            elif caller == self.SA_C.save:
                # Step 7: output projection — load context, compute y = Wo @ c
                self.addStartEvent(self.SA_O.load,
                                   {"src": self.MEM_0(1280, 256),
                                    "dst": self.SA_O(0),
                                    "args": "load context for output proj"})
                self.printEvent(event)

            # --- Output projection ---
            elif caller == self.SA_O.load:
                self.addStartEvent(self.SA_O.compute,
                                   {"args": "compute y = Wo @ c"})
                self.printEvent(event)

            elif caller == self.SA_O.compute:
                self.addStartEvent(self.SA_O.save,
                                   {"src": self.SA_O(256, 256),
                                    "dst": self.MEM_0(1536),
                                    "args": "save output y"})
                self.printEvent(event)

            elif caller == self.SA_O.save:
                self.printEvent(event)
                self.addFinishEvent()
