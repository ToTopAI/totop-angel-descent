"""The camera negative, lens diffusion and display rendering pass."""
from pathlib import Path
import numpy as np
import moderngl as gl
class Pass:
    def __init__(self,r):
        self.r=r
        self.levels=[]
        for i in range(1,8):
            tx,buf=r.target(max(2,r.width//(2**i)),max(3,r.height//(2**i)))
            self.levels.append((tx,buf))
    def render(self,src):
        r=self.r
        previous=src
        for i,(tx,buf) in enumerate(self.levels):
            buf.use()
            r.plane('pyramid',params={'level':i},tex={'color':previous})
            previous=tx
        r.output.use()
        inputs={'color':src}
        for i,(mat,buf) in enumerate(self.levels):
            inputs['b'+str(i)]=mat
        r.plane('print',tex=inputs)
