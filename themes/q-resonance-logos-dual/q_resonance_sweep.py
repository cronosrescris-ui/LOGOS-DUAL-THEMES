import numpy as np
total=coherent=0; best=(-1,None)
dose=np.arange(256,dtype=np.int64)[None,:,None]
coll=np.arange(1024,dtype=np.int64)[None,None,:]
for torsion in range(0,1000,100):
  for start in range(0,1024,64):
    coh=np.arange(start,start+64,dtype=np.int64)[:,None,None]
    residual=np.maximum(0,dose-coh//10-21)
    balance=1000-np.abs(np.minimum(coh,1000)-np.minimum(coll,1000))
    regen=np.minimum(1000,coh-dose+(np.minimum(dose,coh//10+21)*1000//np.maximum(1,dose+21))//10)
    mask=(residual==0)&(balance>=500)&(torsion>=500)&(regen>=500)&(coh<=1000)&(coll<=1000)
    coherent+=int(mask.sum()); total+=64*256*1024
    score=np.where(mask,regen+balance,-1); idx=int(np.argmax(score))
    if int(score.flat[idx])>best[0]:
        c,d,k=np.unravel_index(idx,score.shape); best=(int(score.flat[idx]),(int(c)+start,int(d),int(k),torsion))
print(total,coherent,coherent*1000//total,best)
