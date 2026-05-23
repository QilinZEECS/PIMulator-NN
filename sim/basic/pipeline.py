
class Stage(object):
    
    def __init__(self):
        
        self.procs = []
        self.procUpdate = []
        
        self.procCount = 0
        
        self.currentState = 0
    
    def addProcess(self,func,updateFunc):
        
        self.procs.append(func)
        self.procUpdate.append(updateFunc)
        self.procCount += 1
                
    

class Pipeline(object):
    
    def __init__(self):
        
        self.stages = []
        
        self.stageCount = 0
                
    def addStage(self,stage):
        
        self.stages.append(stage)
        
        self.stageCount += 1
        
    def start(self,module):
        
        module.addStartEvent(self.stages[0].procs[0], self.stages[0].procUpdate[0](self.stages[0].currentState))
        
    
        
        
    
    