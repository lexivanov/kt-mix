"""Linear stress tests on a fixed snapshot. Run stress.py input.json output.json."""
import json,re,sys,math,itertools
from functools import lru_cache
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from selection import rosters,N
from pathlib import Path
metrics=['Модели','Сумма APL','Раны','Стойкость','Стрельба','Ближний бой','Против элиты','Против группы']
@lru_cache(None)
def rolls(n,p,c):
 return [(i,j,math.comb(n,i)*math.comb(n-i,j)*p**i*c**j*max(0.,1-p-c)**(n-i-j)) for i in range(n+1) for j in range(n-i+1)]
def rule(r,k):
 q=re.search(r'\b'+k+r' (\d+)',r);return int(q[1])if q else 0
@lru_cache(None)
def attack(a,h,dm,r,save,wounds):
 if '/' not in dm:return 0.
 d,e=map(int,dm.split('/'));a=int(a);hit=int(h[0]);c=(7-(rule(r,'Lethal')or 6))/6
 p=max(0,(7-hit)/6-c)
 rr=(1-c-p)if 'Relentless' in r else 1/6 if 'Ceaseless' in r else 0.
 p*=1+rr;c*=1+rr
 accurate=min(a,rule(r,'Accurate'));total=0
 for n,k,prob in rolls(a-accurate,p,c):
  n+=accurate
  if 'Severe' in r and k==0 and n:n-=1;k+=1
  if 'Rending' in r and k and n:n-=1;k+=1
  dev=k*rule(r,'Devastating')
  if not save:total+=prob*(n*d+k*e+dev);continue
  pierce=max(rule(r,'Piercing'),rule(r,'Piercing Crits')if k else 0)
  for sn,sk,pr in rolls(3-pierce,(6-save)/6,1/6):
   # Allocate critical saves and pairs of normal saves to critical hits.
   best=n*d+k*e
   for x in range(min(k,sk)+1):
    for y in range(min(sn//2,k-x)+1):
     best=min(best,(k-x-y)*e+max(0,n-sn+2*y-sk+x)*d)
   total+=prob*pr*min(wounds,best+dev)
 return total
def vector(u,opt):
 a,m,s,w=u['stats'];surv=w/attack('4','3+','3/4','',s,99)
 v=[1,a,w,surv,0,0,0,0]
 names=[q[0].split(' + ')[0] for q in u['armoury']]
 for melee,name,dice,hit,dam,r in u['weapons']:
  base=name.split(' (')[0]
  if 'Limited' in r:continue
  if u['name']=='Voidsman' and not melee and base!='Lasgun':continue
  if u['name']=='Mutant' and base=='Heavy axe':continue
  if 'Reiver' in u['name'] and 'Bolt carbine'==names[opt] and base=='Combat knife':continue
  if not melee and len(names)>1 and base in names and base!=names[opt]:continue
  if melee:v[5]=max(v[5],attack(dice,hit,dam,r,0,99));continue
  for k,sv,hp in [(4,4,10),(6,3,14),(7,5,7)]:
   hits=2 if k==7 and ('Blast' in r or 'Torrent' in r) else 1
   v[k]=max(v[k],hits*attack(dice,hit,dam,r,sv,hp))
 return np.round(v,3)
def solve(A,ids):
 cols=[];caps=[];V=[]
 for i in ids:
  for j,u in enumerate(A[i]['units']):
   if not u['max']:continue
   for o,(name,ap) in enumerate(u['armoury']):
    cols.append((i,j,o,name,u['points'],ap))
    cap=u['max']
    if (i,j) in {(1,4),(3,7),(4,2),(9,3),(12,3),(19,4),(22,7),(22,11),(23,7),(24,10),(25,3),(40,1),(42,3),(48,3),(48,4)}:cap=1
    caps.append(cap);V.append(vector(u,o))
 n=len(cols);sz=n+len(ids);rows=[];low=[];high=[]
 def mask(f):return np.array([int(f(i,j,name)) for i,j,o,name,op,ap in cols]+[0]*len(ids))
 def add(q,h,l=-np.inf):
  if q.any():rows.append(q);low.append(l);high.append(h)
 def group(i,js):return mask(lambda t,j,b:t==i and j in js)
 def eq(i,j):return group(i,[j])
 money=np.array([v[4] for v in cols]+[0]*len(ids));arm=np.array([v[5]for v in cols]+[0]*len(ids))
 add(money,1000);add(arm,6)
 add(mask(lambda i,j,b:A[i]['units'][j]['leader'] and (i,j)!=(4,0)),1)
 add(np.r_[np.zeros(n),np.ones(len(ids))],3,2)
 for k,i in enumerate(ids):
  y=np.eye(1,sz,n+k)[0];g=mask(lambda t,j,b:t==i)
  add(y-g,0)
  add(mask(lambda t,j,b:(A[t]['units'][j]['slot']*2 if t==i else 0))-2*N[i]*y,0)
  for j,u in enumerate(A[i]['units']):
   if u['max']:add(eq(i,j)-u['max']*y,0)
 for i,js,h in [(3,[7,9],3),(4,[2,7],3),(4,[12,13,14],1),(10,[3,4,9],1),(22,[0,1,4,5],5),(22,[6,10],1),(22,[8,12],1),(22,[4,5,7,11],7),(25,[3,5],4),(37,[2,3],3),(48,[1,2,6,7],2)]:
  if i in ids:add(group(i,js),h)
 for i,names,h in [(49,['Fusion blaster'],2),(5,['Transdimensional isolator'],1),(3,['Plasma pistol','Plasma gun'],1),(8,['Blaster','Wraithcannon'],1),(18,['Blast pistol','Blaster','Dark lance'],2),(30,['Plasma pistol','Plasma gun','Meltagun'],2),(39,['Plasma gun','Meltagun'],1),(39,['Ministorum flamer'],1)]+[(i,[name],1) for i,name in [(1,'Meltagun'),(44,'Fusion pistol'),(44,'Neuro disruptor'),(45,'Warpflame pistol'),(22,'Arc rifle'),(22,'Plasma caliver'),(22,'Transuranic arquebus')]]+[(1,['Incendine igniter'],3)]:
  if i in ids:add(mask(lambda t,j,b:t==i and b in names),h)
 if 3 in ids:add(mask(lambda t,j,b:t==3 and j not in [0,5,8,12]),9)
 if 4 in ids:
  add(mask(lambda t,j,b:t==4 and j not in [0,8,11,12,13,14]),9)
  add(eq(4,0)+mask(lambda i,j,b:i!=4 and A[i]['units'][j]['leader']),1)
  add(0.5*eq(4,11)+2*group(4,[12,14])+3*eq(4,13),3)
  # two Familiars per selection; use counts 0,2 via a separate binary below
 for i,j,k in [(23,3,9),(23,5,10),(12,5,4)]:
  if i in ids:add(eq(i,j)-eq(i,k),0)
 for i,j,k in [(23,3,5),(26,1,7)]:
  if i in ids:add(eq(i,j)-eq(i,k),0,0)
 if 4 in ids:
  add(eq(4,11),2)
  rows=[np.r_[r,0] for r in rows];rows.append(np.r_[eq(4,11),-2]);low.append(0);high.append(0)
  money=np.r_[money,0];arm=np.r_[arm,0];sz+=1
 matrix=np.array(rows);bounds=Bounds(0,caps+[1]*(sz-n));constraints=LinearConstraint(matrix,low,high)
 V=np.array(V);res=[]
 for k in range(len(metrics)):
  obj=np.r_[V[:,k],np.zeros(sz-n)]
  r=milp(-obj-money*1e-8,integrality=1,bounds=bounds,constraints=constraints,options={'mip_rel_gap':0})
  assert r.success,r.message
  x=np.rint(r.x).astype(int);assert np.all(matrix@x<=high) and np.all(matrix@x>=low)
  res.append(dict(value=round(float(x@obj),3),op=int(x@money),ap=int(x@arm),picks=[[i,j,o,int(q)] for (i,j,o,*_),q in zip(cols,x) if q]))
 return res
def test(D):
 A=D['teams'];ref={};out={}
 for i,z in enumerate(A):
  X=np.array(list(rosters(i,z['units'])))
  assert X.shape[0]==z['count'] and (X@np.array([u['points'] or 0 for u in z['units']])).max()==1000
  W=np.array([np.max([vector(u,o)for o in range(len(u['armoury']))],axis=0) for u in z['units']])
  ref[z['team']]=np.round((X@W).max(axis=0),3).tolist()
 for f in sorted(set(z['faction']for z in A)):
  out[f]=solve(A,[i for i,z in enumerate(A)if z['faction']==f])
  print(f,[x['value']for x in out[f]],flush=True)
 return dict(metrics=metrics,ref=ref,results=out)
if __name__=='__main__':
 Path(sys.argv[2]).write_text(json.dumps(test(json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))),ensure_ascii=False,indent=2),encoding='utf8')
