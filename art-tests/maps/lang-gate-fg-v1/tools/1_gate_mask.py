import cv2,numpy as np
im=cv2.imread('src.png'); H,W=im.shape[:2]
polys=[
 [(1218,2266),(1234,2266),(1240,2300),(1250,2311),(1288,2313),(1290,2341),(1267,2343),(1267,2471),(1260,2484),(1281,2484),(1281,2525),(1278,2568),(1177,2568),(1175,2525),(1180,2484),(1186,2478),(1186,2343),(1164,2341),(1164,2315),(1200,2311),(1212,2300)],
 [(1272,2360),(1320,2358),(1326,2383),(1342,2363),(1366,2347),(1380,2337),(1398,2322),(1424,2339),(1442,2351),(1462,2367),(1480,2391),(1486,2358),(1522,2358),(1533,2398),(1533,2441),(1525,2441),(1525,2545),(1464,2545),(1466,2441),(1450,2390),(1434,2404),(1400,2396),(1376,2391),(1350,2401),(1339,2432),(1341,2547),(1271,2547),(1275,2441),(1265,2439),(1265,2396),(1276,2396)],
 [(1567,2266),(1583,2266),(1590,2300),(1600,2311),(1638,2313),(1638,2341),(1614,2343),(1614,2478),(1600,2484),(1623,2484),(1627,2526),(1625,2577),(1523,2577),(1523,2526),(1527,2484),(1540,2480),(1538,2343),(1512,2341),(1512,2315),(1548,2311),(1560,2300)],
]
poly=np.zeros((H,W),np.uint8)
for p in polys: cv2.fillPoly(poly,[np.array(p,np.int32)],255)
np.save('poly.npy',poly)
k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
gc=np.full((H,W),cv2.GC_BGD,np.uint8)
gc[cv2.dilate(poly,k(10))>0]=cv2.GC_PR_BGD
gc[poly>0]=cv2.GC_PR_FGD
gc[cv2.erode(poly,k(7))>0]=cv2.GC_FGD
x0,y0,x1,y1=1120,2230,1680,2620
sub=gc[y0:y1,x0:x1].copy(); bm=np.zeros((1,65),np.float64); fm=np.zeros((1,65),np.float64)
cv2.grabCut(im[y0:y1,x0:x1],sub,None,bm,fm,6,cv2.GC_INIT_WITH_MASK)
m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=np.where((sub==1)|(sub==3),255,0)
# keep only components overlapping sure-fg, fill holes
n,lab=cv2.connectedComponents(m); sure=cv2.erode(poly,k(7))>0
keep=np.zeros_like(m)
for i in range(1,n):
    if (sure&(lab==i)).any(): keep[lab==i]=255
m=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,k(2))
cv2.imwrite('mask_hard.png',m)
ov=im.copy(); ov[m>0]=(0.5*ov[m>0]+[0,0,127]).astype(np.uint8)
cnt,_=cv2.findContours(poly,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov,cnt,-1,(255,255,0),1)
c=cv2.resize(ov[2250:2600,1150:1650],None,fx=1.8,fy=1.8,interpolation=cv2.INTER_NEAREST); cv2.imwrite('ov.png',c)
print(m.sum()//255, poly.sum()//255)
