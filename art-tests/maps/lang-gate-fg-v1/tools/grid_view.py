import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1]); x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6])
c=im[y0:y1,x0:x1].copy(); c=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST)
for x in range((x0//20+1)*20,x1,20):
    X=int((x-x0)*sc); cv2.line(c,(X,0),(X,c.shape[0]),(0,0,255) if x%100==0 else (80,80,80),1)
    if x%100==0: cv2.putText(c,str(x),(X+2,12),0,0.4,(0,0,255),1)
for y in range((y0//20+1)*20,y1,20):
    Y=int((y-y0)*sc); cv2.line(c,(0,Y),(c.shape[1],Y),(0,0,255) if y%100==0 else (80,80,80),1)
    if y%100==0: cv2.putText(c,str(y),(2,Y-2),0,0.4,(0,0,255),1)
cv2.imwrite(sys.argv[7],c)
