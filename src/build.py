import json,csv,sys
from pathlib import Path
def read(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def write_html(raw):
 t=Path('template.html').read_text(encoding='utf8')
 assert t.count('@@DATA@@')==1
 Path('../index.html').write_text(t.replace('@@DATA@@',raw.replace('<',r'\u003c')),encoding='utf8')

if sys.argv[1:]==['--html-only']:
 write_html(Path('../KT-Mix-DATA.json').read_text(encoding='utf8'))
 sys.exit()

d=read('draft')
d['version']='0.7'
d.pop('referenceChanges',None)
d['core'][5]=d['core'][5].replace('0.6','0.7').replace('0.5','0.6')
d['core'][8]=d['core'][8].split(' Для сравнения')[0]
d['method'][1]=d['method'][1].replace('v0.5','v0.6')
d['method'][5]='Поправки v0.7|Стартовая цена — OP версии 0.6. Добавляем экспертную поправку adjustOP за выявленные в тестах преимущества или потери роли. Затем нормируем всю команду. Индексы и полезность описывают предыдущую оценку и повторно не прибавляются.'
for i,(a,b) in enumerate([('9.7','9.10'),('1.1','11.6'),('4.6','4.10')]):
 d['presets'][i][1]=' '.join(b if x==a else x for x in d['presets'][i][1].split())
d['stress']={s:read(s) for s in ('before','after')}
A=d['teams']
for key,r in d['stress'].items():
 for f,rows in r['results'].items():
  assert len(rows)==8
  for x in rows:
   p=x['picks']
   assert 2<=len(set(i for i,j,o,n in p))<=3 and all(A[i]['faction']==f for i,j,o,n in p)
   assert sum(A[i]['units'][j]['old' if key=='before' else 'points']*n for i,j,o,n in p)==x['op']<=1000
   assert sum(A[i]['units'][j]['armoury'][o][1]*n for i,j,o,n in p)==x['ap']<=6
with open('../prices.csv','w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h,delimiter=';')
 w.writerow(['Фракция','Команда','Боец','OP 0.6','OP 0.7','Разница','Предел','Статус','Обоснование','ID'])
 for z in A:
  for u in z['units']:
   w.writerow([z['faction'],z['team'],u['name'],u['old'],u['points'],u['points']-u['old'] if u['points'] else '',u['max'],u.get('status'),u['reason'],u['id']])
raw=json.dumps(d,ensure_ascii=False,separators=(',',':'))
Path('../KT-Mix-DATA.json').write_text(raw,encoding='utf8')
write_html(raw)
