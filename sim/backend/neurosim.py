import sim.backend.lib.neurosim as ns
import sim.config as cfg

param = ns.Param(cfg.deviceType, cfg.accessType, 1/cfg.clkCycle, cfg.featureSize,cfg.processNode)
tech = ns.Tech()
tech.initialize(param)
memCell = ns.MemCell()
memCell.initialize(param) 
