import sim.config as cfg

from .print import printError

def formatLatency(latencyIntick):
                
    latency = latencyIntick*cfg.timeStep
    
    if latency < 1e-6:
            
        return str(round(latency * 1e9,2)) + " ns"
    
    elif latency < 1e-3:
            
        return str(round(latency * 1e6,2)) + " us"

    elif latency < 1:
            
        return str(round(latency * 1e3,2)) + " ms"

    elif latency < 3600:
            
        return str(round(latency,2)) + " s"
        
    else:
            
        printError("Try to format a latency result greater than 1 hour. Afterall, a real simulator should be durable. There might be some errors in backend configuration.")
        
def formatArea(areaInm2):
                
    if areaInm2 < 1e-6:
            
        return str(round(areaInm2 * 1e12,2)) + " um^2"
    
    elif areaInm2 < 1:
            
        return str(round(areaInm2 * 1e6,2)) + " mm^2"
        
    else:
            
        printError("Try to format an area result greater than 1m^2. I love something big. There might be some errors in backend configuration.")
        
def formatEnergy(energyInJ):
                
    if energyInJ < 1e-12:
            
        return str(round(energyInJ * 1e15,2)) + " fJ"
        
    elif energyInJ < 1e-9:
            
        return str(round(energyInJ * 1e12,2)) + " pJ"
    
    elif energyInJ < 1e-6:
            
        return str(round(energyInJ * 1e9,2)) + " nJ"
    
    elif energyInJ < 1e-3:
        
        return str(round(energyInJ * 1e6,2)) + " uJ"
    
    elif energyInJ < 1:
        
        return str(round(energyInJ * 1e3,2)) + " mJ"
    
    elif energyInJ < 1e3:
        
        return str(round(energyInJ ,2)) + " J"

    elif energyInJ < 1e6:
        
        return str(round(energyInJ*1e-3 ,2)) + " kJ"
        
    else:
            
        printError("Try to format an energy  greater than MJ. Such a HOT design! AWSL! There migh be some errors in backend configuration.")