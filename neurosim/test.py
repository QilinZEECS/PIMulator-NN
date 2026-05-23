import neurosim as ns

import torch
param = ns.Param("RRAM","1T1R",1e9,40e-9,32)

ns.initialize("RRAM","1T1R",1e9,40e-0,32)


tech = ns.Tech()

tech.initialize(param)

memCell = ns.MemCell()

memCell.initialize(param)

def buildXB():
    
    xb = ns.SubArray(param,tech,memCell)
    xb.initialize(128,128)

    xb.calculateArea()
    
    return xb

def xx(xb):
    
    xb.calculateLatency()
    xb.calculateEnergy()

xb = buildXB()
xx(xb)
    #print(sram.area*1e12)
#print(xb.area)
#print(xb.energy)
#print(xb.latency)
xb.report()
#import torch
#import torch.nn as nn
