"""Sunlit dust in the archway. All motes have world positions and depth-test against the nave."""
import moderngl as gl
class Pass:
    def __init__(self,r):
        self.r=r
        p=r.shader('dust','dust')
        self.program=p
        self.billboard=r.c.vertex_array(p,[])
    def render(self):
        r=self.r
        if r.t>5.7:return
        r.alpha(True,True)
        r.scene.depth_mask=False
        r.vars(self.program)
        self.billboard.render(gl.TRIANGLES,vertices=6,instances=806)
        r.scene.depth_mask=True
