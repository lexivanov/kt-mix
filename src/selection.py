import numpy as np
N=[6,10,8,14,13,8,9,14,9,14,5,10,11,5,12,10,11,8,9,10,10,8,10,11,12,10,10,8,6,9,6,6,8,10,12,6,6,11,5,11,9,11,11,11,8,5,6,8,14,7]
fix={1:[0,5],5:[0,1,2,3,3,3,4,4],7:[0,1,1,2,3]+[4]*9,10:[],11:[0,1,2,3,4,5,6,6,6,6],13:[0,1,2,3,3],16:[0,1,2,3,4,4,4,5,5,5,5],21:[3,4],24:[0,1],32:[0,7,8,9],39:[0,1],41:[0,1],42:[0,6],43:[0,1],45:[],46:[7],47:[0,1,1],49:[0,6,7]}
rep=[[4,7],[3],[1,3,5],[12],[8],[],[7],[],[9],[8],[],[],[10],[],[10],[10],[],[1],[1],[10],[7],[6,8],[4,5,9,13],[1],[],[6],[2],[4],[9],[5],[5],[7],[1],[6],[1],[6,10,12],[],[9],[4],[],[5],[10],[7],[6],[2],[5,9],[4],[3,5],[8],[2]]
limits={1:{4:2},3:{7:3},4:{2:3,11:2},6:{3:2},9:{3:4},12:{3:2,9:4},14:{5:2},19:{4:3},22:{7:3,11:3},23:{7:2},24:{10:2},25:{3:4},33:{10:2},34:{8:2},37:{2:3,3:3},39:{8:4},40:{1:2},42:{3:2},48:{3:2,4:2}}
weight={3:{5:2,8:2},4:{11:.5,12:2,13:3,14:2},23:{3:.5,5:.5},26:{1:.5,7:.5},34:{10:2},45:{j:.5 for j in range(6,10)},48:{j:2 for j in [1,2,6,7]}}
def ok(i,x):
 if i==3:return x[7]+x[9]<=3 and 2*(x[5]+x[8])+x[12]>=4
 if i==4:return x[2]+x[7]<=3 and sum(x[12:15])<=1 and x[11]!=1 and 2*x[12]+3*x[13]+2*x[14]+x[11]/2<=3<=2*x[12]+3*x[13]+2*x[14]+x[11]/2+x[8]
 if i==9:return x[8]>=4
 if i==10:return x[3]+x[4]+x[9]<=1
 if i==22:return x[6]+x[10]<=1 and x[8]+x[12]<=1 and x[4]+x[5]+x[0]+x[1]<=5 and x[7]+x[11]<=3 and x[4]+x[5]+x[7]+x[11]<=7
 if i==23:return x[3]<=x[9] and x[5]<=x[10]
 if i==25:return x[3]+x[5]<=4
 if i==37:return x[2]+x[3]<=3
 if i==45:return sum(x[:3])>=1
 if i==48:return x[1]+x[2]+x[6]+x[7]<=2
 return True
def rosters(i,u):
 n=N[i];l=len(u);leaders=[j for j,y in enumerate(u) if y['leader']] if i in (0,2,21,22,28,35) else []
 forced=fix.get(i,[] if leaders else [0]);w=[weight.get(i,{}).get(j,1) for j in range(l)]
 caps=[limits.get(i,{}).get(j,n if j in rep[i] else 1) for j in range(l)]
 for j in range(l):
  if j in forced or j in leaders or (i==24 and j>10) or (i==7 and j>4) or (i==16 and j>5):caps[j]=0
 order=sorted([j for j in range(l) if caps[j]],key=caps.__getitem__)
 def gen(p,left):
  if p==len(order):
   if left==0 and ok(i,x):yield x.copy()
   return
  j=order[p]
  for v in range(min(caps[j],int(left/w[j]))+1):
   x[j]=v;yield from gen(p+1,left-v*w[j])
 for j in leaders or [None]:
  x=[forced.count(k)+int(k==j) for k in range(l)];yield from gen(0,n-sum(x))
from scipy.optimize import milp,LinearConstraint,Bounds
def quantize(X,p):
 # nearest prices with 5 OP granularity, maximizing reference hits exactly
 goal=p/5
 best=X[(X@goal).argmax()]
 cuts=[best]
 for _ in range(500):
  # Four nearby integers per card. Minimize total squared error in OP.
  vals=np.floor(goal)[:,None]+np.arange(-1,3)
  V=np.repeat(np.eye(len(p)),4,axis=1)*vals.ravel()
  one=np.repeat(np.eye(len(p)),4,axis=1)
  req=LinearConstraint(np.array(cuts)@V,[200]+[-np.inf]*(len(cuts)-1),200)
  opt=milp(((vals-goal[:,None])**2).ravel(),integrality=1,bounds=Bounds(0,1),constraints=[req,LinearConstraint(one,1,1)])
  assert opt.success
  v=np.rint(V@opt.x).astype(int);t=X@v
  if t.max()==200:return v*5
  cuts.append(X[t.argmax()])
 raise ValueError('Не найдено решение')
