

from sim.arch.cnn.example_2.top import Top

##define top simulator
pim = Top()




#build simulator
pim.build()

pim.initializeSW()

#pim.printModelMapFile()


#import numpy as np

#from sim.sw.model import model
#from sim.sw.image import simpleImage
#load model from example
#pim.initializeSW(model,simpleImage)

#dataIn = np.ones([256])
#matrixIn = np.ones([256,256])
#dataOut = np.dot(matrixIn,dataIn)

#pim.CPU_0.dataIn = dataIn
#pim.MEM_0.dataMem[0:256] = dataIn
#pim.SubArray_0.dataMem = matrixIn

#print(pim.DDR_0.subModules['MEM_0'].dataMem)

pim.simulate()

#dataOut_x = pim.MEM_0.dataMem[256:512]
#dataOut_x = pim.DIMM_0.MEM_0.dataMem[0]
#print(dataOut_x)
#print(dataOut,dataOut_x)

#print('Simulator Output:',pim.DDR_0.BUF_0.dataIn)
#a=emb(index,offset)
#print('Torch Output:',a.data.numpy().reshape(-1))

#print(sum(dataOut == dataOut_x) == 256)

pim.reportResults()

pim.reportPowerTrace()





