import onnxruntime as o,cv2,numpy as np,glob,os
s=o.InferenceSession('isnet.onnx'); n=s.get_inputs()[0].name
def matte(im):
  x=cv2.cvtColor(cv2.resize(im,(1024,1024)),cv2.COLOR_BGR2RGB).astype('f4')/255-.5
  y=s.run(None,{n:x.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
  return cv2.resize(y,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
os.makedirs('c',exist_ok=True)
im=cv2.imread('/home/claude/yoramdikman-del/photo-store/media/1005003416182958/img_01.jpg'); cr=im[190:700,150:680]
cv2.imwrite('c/hero.png',np.dstack([cr,(matte(cr)*255).astype('u1')]))
for f in sorted(glob.glob('f/*.png')):
  im=cv2.imread(f)[:, 300:1000]; cv2.imwrite('c/'+os.path.basename(f),np.dstack([im,(matte(im)*255).astype('u1')]))
