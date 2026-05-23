from sim.basic import SimObj, process

from sim.module import DRAMBank, Bus, VPU, SRAM

class DDR(SimObj):

    def __init__(self, name = "Top",ddr_num = 4):
        super(DDR,self).__init__(name)
        
        self.DDR_NUM = ddr_num
                
        self.currentVPUIndex = []
        
        self.vpuIndex = []
        
        self.vpuBatchIdx = []
        
        for i in range(self.DDR_NUM):
            
            self.vpuIndex.append([])
            self.vpuBatchIdx.append([])
            self.currentVPUIndex.append(0)
        
        self.finishedVPU = 0
        
        self.embeddingOutSize = None

    def buildHW(self):  
        
        self.BUF_0 = VPU()
        
        for i in range(self.DDR_NUM):
            
            vpu = 'VPU_' + str(i)
            mem = 'MEM_' + str(i)
            
            self.addModule(DRAMBank(mem))
            self.addModule(VPU(vpu))
            self.bind(mem,vpu)
            self.bind(vpu,'BUF_0')
        
        
        
    def assignAddress(self,addr):
        
        for i in range(self.DDR_NUM):
            
            name = 'MEM_' + str(i)
            
            if addr < (i+1)*self.subModules[name].sizeInbyte:      
    
                return {'newAddr':addr - i*self.subModules[name].sizeInbyte, "targetData":self.subModules[name],'moduleIdx':i}

            
    @process 
    def sparseLengthSum(self,event):
        
        action = event.action
        
        if action == 'start':
        
            index = event.params['index']
            
            batchOffset = event.params['batchOffset'] + [len(index)]
            
            sampleIdx = 0



            for i in range(len(event.params['index'])):
                
                if i == batchOffset[sampleIdx+1]:
                    
                    sampleIdx += 1
                
                newaddr = self.assignAddress(index[i]*self.embeddingOutSize)['newAddr']
                
                moduleIdx = self.assignAddress(index[i]*self.embeddingOutSize)['moduleIdx']
                                
                self.vpuIndex[moduleIdx].append(newaddr)
                self.vpuBatchIdx[moduleIdx].append(sampleIdx)
            
            #print(self.vpuIndex, self.vpuBatchIdx)
            
            #exit()     
            
            for i in range(self.DDR_NUM):
                
                if len(self.vpuIndex[i]) != 0:
                    
                    vpu = 'VPU_' + str(i)
                    mem = 'MEM_' + str(i)
                
                    self.addStartEvent(self.subModules[vpu].load, {'src':self.subModules[mem](self.vpuIndex[i][0],self.embeddingOutSize),'dst':self.subModules[vpu](0),'args':'to load data for index ' + str(self.vpuIndex[i][0])+ ' in sample ' + str(self.vpuBatchIdx[i][0]) })
                    
                else:
                    
                    self.finishedVPU += 1
                    
        if action == 'finish':
            
            self.printEvent(event)
            
            caller = event.caller
            
            for i in range(self.DDR_NUM):
                
                vpu = 'VPU_' + str(i)
                mem = 'MEM_' + str(i)
                
                if caller == self.subModules[vpu].load:
                                        
                    self.currentVPUIndex[i] += 1
                    
                    if len(self.vpuIndex[i]) == 1:
                        
                        self.addStartEvent(self.subModules[vpu].save,{'io':'io_BUF_0','src':self.subModules[vpu](0,self.embeddingOutSize),'dst':self.BUF_0(0),'args':'to save data of '+ vpu +"."})

                    else:
                                                
                        self.addStartEvent(self.subModules[vpu].compute,{'args':"to compute sum of "+vpu+"."})
                        
                if caller == self.subModules[vpu].compute:
                                        
                    if self.currentVPUIndex[i] < len(self.vpuIndex[i]):
                        
                        self.addStartEvent(self.subModules[vpu].load, {'src':self.subModules[mem](self.vpuIndex[i][self.currentVPUIndex[i]],self.embeddingOutSize),'dst':self.subModules[vpu](0),'args':'to load data. to load data for index ' + str(self.vpuIndex[i][self.currentVPUIndex[i]])+ ' in sample ' + str(self.vpuBatchIdx[i][self.currentVPUIndex[i]]) })
                    
                    if self.currentVPUIndex[i] == len(self.vpuIndex[i]):
                        
                        self.addStartEvent(self.subModules[vpu].save,{'io':'io_BUF_0','src':self.subModules[vpu](self.embeddingOutSize,self.embeddingOutSize),'dst':self.BUF_0(0),'args':'to save data of '+ vpu +"."})
                         
                if caller == self.subModules[vpu].save:
                    
                    self.finishedVPU += 1
                                                            
                    if self.finishedVPU == self.DDR_NUM:
                    
                        self.addFinishEvent()
                
                
        
        
            
