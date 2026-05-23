# PIMulator

An event-driven simulator for **Processing-In-Memory (PIM)** architectures, designed to evaluate the performance, energy, and area of in-memory computing systems for neural network inference.

## Overview

PIMulator lets you describe a custom PIM hardware architecture in Python, map a neural network model onto it, and run a cycle-accurate simulation. After simulation it reports:

- **Latency** — end-to-end inference time
- **Energy** — total dynamic energy consumption
- **Area** — total silicon area

The simulator is event-driven: hardware modules communicate by posting events to a global event queue, with each event carrying a timestamp and payload. This models the real timing of data movement and computation across memory arrays, buses, and processing units.

## Architecture

```
PIMulator/
├── main.py                  # Entry point
├── sim/
│   ├── config.py            # Global simulation parameters
│   ├── basic/               # Core simulation engine
│   │   ├── simObj.py        # Base class for all hardware modules
│   │   ├── topObj.py        # Top-level simulation controller
│   │   ├── nnObj.py         # Neural network-aware top-level
│   │   ├── event.py         # Event and EventQueue
│   │   └── process.py       # @process decorator for event handlers
│   ├── module/              # Reusable hardware modules
│   │   ├── subarray.py      # PIM SubArray (core compute unit)
│   │   ├── sram.py          # SRAM buffer
│   │   ├── bus.py           # Shared bus interconnect
│   │   ├── cpu.py           # CPU module
│   │   ├── dimm.py          # DRAM DIMM
│   │   ├── mac.py           # Multiply-accumulate unit
│   │   └── vpu.py           # Vector processing unit
│   ├── arch/                # Example architectures
│   │   ├── cnn/             # CNN inference architectures (3 examples)
│   │   ├── mlp/             # MLP inference architectures (6 examples)
│   │   └── nmp/             # Near-memory processing architecture
│   ├── backend/             # Hardware parameter backends
│   │   ├── utils.py         # Backend dispatch logic
│   │   ├── neurosim.py      # NeuroSim binding (SubArray)
│   │   └── lib/             # Compiled C++ extensions
│   └── sw/                  # Software model utilities
├── neurosim/                # NeuroSim C++ source
├── nvsim/                   # NVSim C++ source
└── cacti-master/            # CACTI C++ source
```

## Installation

### Prerequisites

- Python 3.11 (recommended; Boost.Python is incompatible with Python 3.12+)
- conda (for environment management)
- Xcode Command Line Tools (macOS)

### Setup

**1. Create a Python 3.11 environment:**

```bash
conda create -n pimulator python=3.11 -y
conda activate pimulator
```

**2. Install Python dependencies:**

```bash
pip install numpy matplotlib torch --index-url https://download.pytorch.org/whl/cpu
```

**3. Install Boost.Python (required to build C++ backends):**

```bash
conda install -c conda-forge boost libboost-python -y
```

**4. Build the C++ backend libraries (macOS arm64):**

```bash
# Set paths
CONDA_ENV=$(conda info --base)/envs/pimulator
PYTHON_INC=$CONDA_ENV/include/python3.11
BOOST_INC=$CONDA_ENV/include
BOOST_LIB=$CONDA_ENV/lib
PYTHON_LIB=$CONDA_ENV/lib

# Build neurosim
cd neurosim
g++ -lm -pthread -O3 -std=c++11 -march=native -funroll-loops -w \
  -I$PYTHON_INC -I$BOOST_INC -fPIC -shared \
  neurosim.cpp Param.cpp Technology.cpp MemCell.cpp SubArray.cpp FunctionUnit.cpp \
  formula.cpp Adder.cpp RowDecoder.cpp MultilevelSAEncoder.cpp Mux.cpp \
  WLDecoderOutput.cpp DFF.cpp DeMux.cpp Precharger.cpp SenseAmp.cpp \
  DecoderDriver.cpp SRAMWriteDriver.cpp ReadCircuit.cpp SwitchMatrix.cpp \
  ShiftAdd.cpp WLNewDecoderDriver.cpp NewSwitchMatrix.cpp CurrentSenseAmp.cpp \
  MultilevelSenseAmp.cpp Buffer.cpp \
  -L$BOOST_LIB -lboost_python311 -L$PYTHON_LIB -lpython3.11 \
  -Wl,-rpath,$BOOST_LIB -Wl,-rpath,$PYTHON_LIB \
  -o ../sim/backend/lib/neurosim.so

# Build nvsim
cd ../nvsim
g++ -lm -pthread -O3 -std=c++11 -march=native -funroll-loops -w \
  -I$PYTHON_INC -I$BOOST_INC -fPIC -shared \
  nvsim.cpp InputParameter.cpp RowDecoder.cpp MemCell.cpp OutputDriver.cpp \
  Technology.cpp SenseAmp.cpp BasicDecoder.cpp PredecodeBlock.cpp SubArray.cpp \
  Mat.cpp BankWithHtree.cpp BankWithoutHtree.cpp Wire.cpp Result.cpp \
  formula.cpp FunctionUnit.cpp Bank.cpp Comparator.cpp Mux.cpp Precharger.cpp \
  -L$BOOST_LIB -lboost_python311 -L$PYTHON_LIB -lpython3.11 \
  -Wl,-rpath,$BOOST_LIB -Wl,-rpath,$PYTHON_LIB \
  -o ../sim/backend/lib/nvsim.so
cd ..

# Sign the libraries (macOS only)
codesign --force --sign - sim/backend/lib/neurosim.so
codesign --force --sign - sim/backend/lib/nvsim.so
```

> **Note:** On Linux, omit the `codesign` step. Adjust `boost_python311` and `python3.11` to match your Python version.

## Running an Example

```bash
conda activate pimulator
python main.py
```

Expected output:

```
[PIMulator]: Start to build Top...
[PIMulator]: Start to load model....
[PIMulator]: Start to load input tensor....
[PIMulator]: Start simulation....
[PIMulator]: Finish simulation!
[PIMulator]: -------Latency Results-------
            Total processing latency: 4.96 us
            Top.run: 4.96 us
[PIMulator]: -------Energy Results-------
            Top: 1.05 uJ
[PIMulator]: -------Area Results-------
            Top: 1.38 mm^2
```

`main.py` runs the `cnn/example_2` architecture: a 10-layer VGG-style CNN (3×3 convolutions, 3→512 channels) mapped onto 16 tiles, each containing 18 IMAs (In-Memory Accelerators) with 16 SubArrays of 256×256.

To run a different example, change the import in `main.py`:

```python
# CNN examples
from sim.arch.cnn.example_0.top import Top   # basic single-tile CNN
from sim.arch.cnn.example_1.top import Top   # pipelined CNN with streaming
from sim.arch.cnn.example_2.top import Top   # full VGG mapping (default)
from sim.arch.cnn.example_3.top import Top   # spatial-parallel CNN (intra-layer)
from sim.arch.cnn.example_4.top import Top   # double-buffered CNN (ping-pong prefetch)

# MLP examples
from sim.arch.mlp.example_0.top import Top   # single SubArray baseline
from sim.arch.mlp.example_1.top import Top   # 4 SubArrays in parallel
from sim.arch.mlp.example_2.top import Top   # two layers + ReLU (via SRAM)
from sim.arch.mlp.example_3.top import Top   # two layers + ReLU (via MEM)
from sim.arch.mlp.example_4.top import Top   # direct routing with hierarchical buses
from sim.arch.mlp.example_5.top import Top   # configurable mapping
from sim.arch.mlp.example_6.top import Top   # residual (skip) connection
from sim.arch.mlp.pipeline.top import Top    # 2-stage pipelined MLP (N_BATCHES=4)

# Near-memory processing
from sim.arch.nmp.top import Top             # embedding lookup with DDR

# Transformer
from sim.arch.transformer.example_0.top import Top  # single-head self-attention

# Systolic array
from sim.arch.systolic.example_0.top import Top  # 1D linear systolic chain (4 stages)

# Tiled GEMM
from sim.arch.gemm.tiled.top import Top      # output-stationary row-tiled GEMM (4 tiles)
```

### Architecture Examples Summary

| Path | Architecture | Key pattern |
|---|---|---|
| `cnn/example_0` | Basic CNN tile | Sequential load → compute → save |
| `cnn/example_1` | Streaming CNN | 2D subarray grid + streamData pipeline |
| `cnn/example_2` | VGG-style (16 layers) | Inter-layer pipelining |
| `cnn/example_3` | Spatial-parallel CNN | 4 tiles on same layer, intra-layer parallelism |
| `cnn/example_4` | Double-buffered CNN | Ping-pong IBUF_A/IBUF_B hides DMA latency behind compute |
| `mlp/example_0` | Single-layer MLP | Baseline |
| `mlp/example_1` | Parallel MLP | 4 SubArrays in parallel, counter sync |
| `mlp/example_2` | Two-layer + ReLU | Sequential via shared SRAM |
| `mlp/example_3` | Two-layer + ReLU | ReLU result staged through MEM |
| `mlp/example_4` | Two-layer + ReLU | Hierarchical buses, direct routing |
| `mlp/example_5` | Configurable MLP | Dict-driven address mapping |
| `mlp/example_6` | Residual MLP | Skip connection via VPU accumulation |
| `mlp/pipeline` | Pipelined MLP | 2-stage pipeline: SA0 and SA1 overlap across N batches |
| `nmp/` | Embedding lookup | Sparse index dispatch across 4 DDR channels |
| `transformer/example_0` | Self-attention | Q/K/V → attention → softmax → context → output |
| `systolic/example_0` | 1D systolic chain | 4 SubArrays in series computing W3@W2@W1@W0@x |
| `gemm/tiled` | Tiled GEMM | 4 row-tile SubArrays run in parallel, results concatenated |

## Configuration

Edit `sim/config.py` to change simulation parameters:

```python
simulationMode = "Performance"  # "Performance" or "Function"

# Backend for SubArray timing/energy/area
subarray_backend = "NeuroSIM"  # "NeuroSIM" or "Virtual"

# Backend for SRAM timing/energy/area
sram_backend = "NVSIM"         # "NVSIM", "NeuroSIM", or "Virtual"

# Technology parameters (used by NeuroSIM/NVSIM backends)
deviceType  = "RRAM"    # memory device type
accessType  = "1T1R"    # access transistor config
clkCycle    = 1e-9      # clock period (s)
featureSize = 40e-9     # process node feature size (m)
processNode = 32        # process node (nm)
```

**Backend modes:**

| Backend | Description |
|---|---|
| `NeuroSIM` | Uses the NeuroSim C++ library for physics-based SubArray modelling |
| `NVSIM` | Uses the NVSim C++ library for SRAM modelling |
| `Virtual` | Uses hardcoded representative values; no C++ build required |

Use `Virtual` for quick experiments or when the C++ backends cannot be compiled.

## Writing a Custom Architecture

Create a class that inherits from `TopObj` (or `NNObj` for neural network workloads), implement `buildHW()` to instantiate modules, and implement `run()` as an `@process` to define the event-driven control flow:

```python
from sim.basic import TopObj, process
from sim.module import SRAM, Bus, SubArray

class MyArch(TopObj):

    def buildHW(self):
        self.Bus_0 = Bus("Bus_0")
        self.SubArray_0 = SubArray("SubArray_0", 256, 256)
        self.bind("SubArray_0", "Bus_0")
        self.MEM_0 = SRAM(sizeInbyte=1024)
        self.bind("MEM_0", "Bus_0")

    @process
    def run(self, event):
        if event.action == "start":
            self.addStartEvent(self.SubArray_0.load,
                               {"src": self.MEM_0(0, 256),
                                "dst": self.SubArray_0(0)})

        if event.action == "finish":
            if event.caller == self.SubArray_0.load:
                self.addStartEvent(self.SubArray_0.compute)
            if event.caller == self.SubArray_0.compute:
                self.addFinishEvent()
```

Then in `main.py`:

```python
pim = MyArch()
pim.build()
pim.simulate()
pim.reportResults()
```

## Hardware Modules

| Module | Key parameters | Description |
|---|---|---|
| `SubArray(name, rows, cols)` | row/col size | Analog compute array (MAC in memory) |
| `SRAM(sizeInbyte, wordWidth)` | capacity, word width | On-chip SRAM buffer |
| `Bus(name)` | — | Shared bus for module interconnect |
| `DRAMBank(sizeInbyte)` | capacity | Off-chip DRAM bank |
| `CPU(name)` | — | General-purpose CPU model |
| `MAC(name)` | — | Digital multiply-accumulate unit |
| `VPU(name)` | — | Vector processing unit |

All modules share the same event API (`load`, `save`, `io`, `compute`) and automatically accumulate energy and area statistics.

## Simulation Modes

**Performance mode** (`simulationMode = "Performance"`): tracks timing, energy, and area only — no actual data values are computed. This is the default and is much faster.

**Function mode** (`simulationMode = "Function"`): also simulates actual data movement using NumPy arrays, allowing correctness verification of the mapped algorithm.
