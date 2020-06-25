#from examples.ISAAC.top import Top
#from examples.mydesign_0.top import Top
from examples.AtomLayer.top import Top
Acc = Top("Top")

Acc.build()

Acc.simulate()

Acc.reportHW()

Acc.reportEnergy()
