from model_loader import load_model
import torch.onnx
from model import CNN

input = simpleImage = torch.ones(1,512,32,32)

a = CNN()

torch.onnx.export(a,input,"cnn.onnx", verbose = True)

#a = load_model('bvlc_alexnet/model.onnx')

#print(a)
