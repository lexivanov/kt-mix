"""Price changes relative to the preceding playtest, then projection to 5-OP grid."""
import numpy as np
from selection import rosters,quantize
# Keys are stable operative IDs, values are [requested change before scaling, rationale].
def calibrate(d,patch):
 teams=d['teams']
 byid={u['id']:u for z in teams for u in z['units']}
 assert set(patch)<=byid.keys()
 for i,z in enumerate(teams):
  U=z['units'];X=np.array(list(rosters(i,U)))
  p0=np.array([u['points'] or 0 for u in U]);z['old_lo']=z['lo']
  increment=np.array([patch.get(u['id'],[0])[0] for u in U])
  base=p0+increment
  assert (X@base).max()>0
  p=1000*base/(X@base).max()
  v=quantize(X,p) if increment.any() else p0
  t=X@v
  assert t.max()==1000 and not np.any(v%5)
  for j,u in enumerate(U):
   u.update(old=u['points'],priorAdjustment=u['adjustOP'],adjustOP=int(increment[j]))
   if u['old'] is not None:
    assert v[j]>0
    u.update(points=int(v[j]),targetOP=round(float(p[j]),3))
   u['reason']=patch.get(u['id'],[0,'Коррекция для сохранения эталона команды' if u['old']!=u['points'] else 'Цена сохранена'])[1]
  z.update(count=len(X),lo=int(t.min()),hi=int(t.max()),median=float(np.median(t)),cheap=X[t.argmin()].tolist(),expensive=X[t.argmax()].tolist())
 return d
if __name__=='__main__':
 import json
 from pathlib import Path
 get=lambda f:json.loads(Path(f).read_text(encoding='utf8'))
 Path('draft.json').write_text(json.dumps(calibrate(get('baseline.json'),get('patch.json')),ensure_ascii=False),encoding='utf8')
