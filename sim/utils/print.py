

def printError(args):
    
    print("[ERROR]:"+args)
    
    exit(-1)
    
def printLogo(args,end = None):
    
    str_ = "[PIMulator]: " + args
    
    if end is None:
        print(str_)
    elif end is "":
        print(str_,end="")
        
    
