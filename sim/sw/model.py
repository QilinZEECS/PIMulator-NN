import torch.nn as nn
      
class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 512, (3,3), bias=False,padding=1)
        self.conv2 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        self.maxpool1 = nn.MaxPool2d((2,2))
        self.conv3 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        self.conv4 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        self.maxpool2 = nn.MaxPool2d((2,2))        
        self.conv5 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        self.conv6 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        self.maxpool3 = nn.MaxPool2d((2,2))
        #self.conv7 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        #self.conv8 = nn.Conv2d(512, 512, (3,3), bias=False,padding=1)
        
    def forward(self,x):
        x = self.conv1(x.unsqueeze(1))
        x = self.norm1(x)
        x = self.relu1(x) # shape: (batch, channels, i1, o1)
        x = self.dropout1(x)
        x = self.maxpool1(x)
        x = self.conv2(x)
        x = self.norm2(x)
        x = self.relu2(x)# shape: (batch, o1, i2, o2)
        x = self.dropout2(x)
        x = self.maxpool2(x)

        return x
 

model = CNN()
