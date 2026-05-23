from sim.basic import TopObj, process, Stage, Pipeline

from sim.module import SRAM, Bus

from sim.module import SubArray

class Top(TopObj):

    def __init__(self, name = "Top"):
        super(Top,self).__init__(name)
        

    def buildHW(self):  
        
        self.Bus_0 = Bus("Bus_0")
        
        self.SubArray_0 = SubArray(256,256)
        self.bind("SubArray_0","Bus_0")
        
        self.MEM_0 = SRAM(sizeInbyte = 1024)
        self.bind("MEM_0","Bus_0")
    
            
        stage = Stage()
        
        stage.addProcess(self.SubArray_0.load,self.updateLoad)
        stage.addProcess(self.SubArray_0.compute,self.updateCompute)
        stage.addProcess(self.SubArray_0.save,self.updateSave)

        self.pipeline = Pipeline()
        
        self.pipeline.addStage(stage)
              
        
    def updateLoad(self,state):
        
        return {"src":self.MEM_0(0,256), "dst":self.SubArray_0(0),"args":"to load data."}

    def updateCompute(self,state):
        
        return {"args":"to perform matrix computation."}

    def updateSave(self,state):
        
        return {"src":self.SubArray_0(256,256), "dst":self.MEM_0(256),"args":"to save data."}
      
      
    @process
    def run(self,event):  
                
        action = event.action
        caller = event.caller
        
        if(action == "start"):
            
            self.pipeline.start(self)
                        
            self.printEvent(event)
            
        if(action == "finish"):
            
            for stageIdx in range(len(self.pipeline.stages)):
                
                procs = self.pipeline.stages[stageIdx].procs
                procUpdate = self.pipeline.stages[stageIdx].procUpdate
                
                for procIdx in range(len(procs)):
                                                                
                    if caller == procs[procIdx]:

                        self.printEvent(event)                        
                        
                        if procIdx == len(procs) - 1:
                                                
                            self.addFinishEvent()
                            
                        else:
                        
                            self.addStartEvent(procs[procIdx + 1],procUpdate[procIdx + 1](self.pipeline.stages[stageIdx].currentState))
                            
                    

        
        
        
        
        
        
        
            
