import sim.config as cfg

from .print import printError

def checkConfig():
    
    if cfg.timeStep > cfg.clkCycle:
        
        printError("The simulation timeStep(" + str(cfg.timeStep) + ") is greater tha clock cycle(" + str(cfg.clkCycle) + ").Check 'timeStep' and 'clkCycle' in './sim/config.py'.")
        


        
checkConfig()