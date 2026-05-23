import nvsim

nvsim.initialize("RRAM",32)

nvsim.calculateResults(1024,32)

print("readLatency:",nvsim.readLatency())
print("readEnergy:",nvsim.readEnergy())
print("area:",nvsim.area())

