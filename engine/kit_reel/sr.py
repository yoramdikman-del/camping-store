import torch,cv2,numpy as np,torch.nn as nn,torch.nn.functional as F
sd=torch.load('g.pth',weights_only=True,map_location='cpu'); sd=sd.get('params',sd)
class N(nn.Module):
    def __init__(s):
        super().__init__(); s.body=nn.ModuleList([nn.Conv2d(3,64,3,1,1),nn.PReLU(64)])
        for _ in range(32): s.body.append(nn.Conv2d(64,64,3,1,1)); s.body.append(nn.PReLU(64))
        s.body.append(nn.Conv2d(64,48,3,1,1))
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return F.pixel_shuffle(o,4)+F.interpolate(x,scale_factor=4,mode='nearest')
n=N(); n.load_state_dict(sd); n.eval()
for i,o in(('../rockbros-repair-kit.jpg','kit4.png'),('/mnt/user-data/uploads/db7813d2-image.jpg','thorn4.png')):
    a=cv2.imread(i)
    with torch.no_grad(): r=n(torch.from_numpy(a[:,:,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()
    b=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); q=(r[:,:,::-1]*255); cv2.imwrite(o,(q*.8+b*.2).clip(0,255).astype(np.uint8))
