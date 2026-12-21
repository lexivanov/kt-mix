const fs=require('fs'),assert=require('assert'),{JSDOM}=require('jsdom')
const html=fs.readFileSync('../index.html','utf8'),storageKey='kt-mix.roster.v1'
function openSite(saved){
 return new JSDOM(html,{runScripts:'dangerously',url:'https://kt-mix.test/',beforeParse(win){
  if(saved)win.localStorage.setItem(storageKey,saved)
 }}).window
}
const w=openSite(),g=x=>w.document.getElementById(x),d=JSON.parse(g('data').textContent)
const release=JSON.parse(fs.readFileSync('../KT-Mix-DATA.json'))
assert(!/v0\.\d|верси[ия] 0\.|стресс-тест|нормировк|медиана|оценка 6\/10|первый тест|поправка до|эталон/i.test(html))
for(const id of ['stress','diff','method','all'])assert(!g(id))
for(const field of ['version','stress','method','ratings'])assert(!(field in d))
assert.deepEqual(d.careRules,release.careRules)
assert.deepEqual(d.presets,release.presets)
assert.deepEqual(d.lab.map(r=>r[1]),release.lab.map(r=>r[1]))
assert(g('core').textContent.includes('Limited'))
assert(g('core').textContent.includes('Одно спасение за Turning Point'))
assert.deepEqual(Array.from(g('pbody').querySelectorAll('th'),el=>el.textContent),['Боец','OP','APts'])
for(const [i,team] of release.teams.entries()){
 const current=d.teams[i]
 for(const key of ['team','faction','rules','url'])assert.deepEqual(current[key],team[key])
 g('plist').value=i
 g('plist').dispatchEvent(new w.Event('change'))
 const rows=g('pbody').querySelectorAll('tr')
 assert.equal(rows.length,team.units.length+1)
 team.units.forEach((u,j)=>{
  const unit=current.units[j]
  for(const key of ['name','points','armoury','leader','max','stats','weapons','traits','careType','care','status'])assert.deepEqual(unit[key],u[key])
  for(const key of ['old','score','reason','review','adjustOP','utility'])assert(!(key in unit))
  assert.equal(rows[j+1].cells[1].textContent,u.points||'—')
  assert.equal(rows[j+1].cells[2].textContent,[...new Set(u.armoury.map(a=>a[1]))].join('/'))
 })
}
g('prices').querySelector('button').click()
assert.equal(g('team').value,'49')
g('catalog').querySelector('[aria-controls="rules49"]').click()
assert(!g('rules49').hidden&&g('rules49').textContent.includes('fusion blaster'))
console.log('Public rules, cards and prices PASS')
for(let b of g('presets').children){b.click();console.log(b.textContent,g('total').textContent);assert(g('total').textContent.startsWith('1000/'));assert(!g('status').className)}
let label=id=>g('carePanel').querySelector('[value="'+id+'"][type=checkbox]').parentElement.textContent
assert(label('43:6:0').includes('Лечение и спасение'));assert(label('43:1:0').includes('Нужен ремонт'));assert(label('49:2:0').includes('Лечение и спасение'))
g('presets').children[1].click();console.log(label('0:5:0'))
w.demo('9.4 11.4 1.6 0.5 0.4');w.change(0,4,1);let change=v=>{let s=g('carePanel').querySelector('select');s.value=v;s.dispatchEvent(new w.Event('change'))}
change('1:6:0');assert(label('0:5:0').includes('Нужен медик'));change('9:4:0')
g('carePanel').querySelector('input[value="0:4:1"]').click();change('11:4:0');assert(label('0:4:1').includes('закрыта'));assert(label('0:4:0').includes('Лечение'));w.removeOne(0,4,0);assert(label('0:4:0').includes('закрыта'))
g('carePanel').querySelector('button').click();assert(label('0:4:0').includes('Лечение'))
for(let b of g('lab').querySelectorAll('button')){b.click();assert(g('active').querySelector('details'))}
// Load reference data through the roster API without shipping reports to players.
function loadPicks(picks){
 const counts={},weapons={}
 for(const [i,j,o,n] of picks){
  const id=i+':'+j
  for(let copy=0;copy<n;copy++){
   const index=counts[id]||0
   weapons[id+':'+index]=o
   counts[id]=index+1
  }
 }
 w.applyRoster({counts,weapons,choices:[new Set(),new Set()],firstTeam:picks[0][0]})
}
for(const [i,team] of release.teams.entries())for(const key of ['cheap','expensive']){
 loadPicks(team[key].map((n,j)=>[i,j,0,n]))
 assert(g('total').textContent.startsWith(team[key==='cheap'?'lo':'hi']+'/'))
}
w.example()
assert(g('total').textContent.includes('1000/1000 OP · 6/6 APts'))
const lineups=Object.values(release.stress.after.results).flat()
assert.equal(lineups.length,72)
lineups.forEach(x=>{
 loadPicks(x.picks)
 assert.equal(g('total').textContent,x.op+'/1000 OP · '+x.ap+'/6 APts')
 assert(!g('status').className,g('status').textContent)
 const text=w.rosterText()
 w.applyRoster(w.parseRoster(text))
 assert.equal(w.rosterText(),text)
})
console.log('72 loads PASS')

// Check navigation and interactions against the bundled, offline HTML.
const one=s=>w.document.querySelector(s)
const click=s=>{const el=one(s);assert(el&&!el.disabled,s);el.click()}
const ploy=(type,id)=>one('#choices [data-type="'+type+'"][value="'+id+'"]')
const choose=(type,id)=>{const el=ploy(type,id);assert(el&&!el.disabled);el.click()}
const tab=name=>click('[data-page="'+name+'"]')
const modal=g('mobile')
// jsdom does not implement the native dialog methods.
if(!modal.showModal){
 modal.showModal=()=>{modal.open=true}
 modal.close=()=>{modal.open=false;modal.dispatchEvent(new w.Event('close'))}
}
w.clearCart()
w.go(49)
assert(g('ployStep').disabled)
tab('preview')
assert(g('sheet').textContent.includes('Отряд пока пуст'))
tab('builder')
const plus='[data-k="49:2"] + button'
click(plus)
click(plus)
click('#openRoster')
assert(modal.open&&modal.contains(g('cart')))
assert.equal(g('count').textContent,'2')
let gun=one('#cart select[data-id="49:2:1"]')
gun.value='1'
gun.dispatchEvent(new w.Event('change'))
assert(g('total').textContent.endsWith('3/6 APts'))
click('#cart button')
assert.equal(one('#cart select').value,'1')
assert.equal(g('count').textContent,'1')
click('#close')
assert(!modal.open&&g('dock').contains(g('roster')))
w.go(34)
click('[data-k="34:1"] + button')
assert(!g('status').className)
click('#openRoster')
click('#continue')
assert(!modal.open&&!g('ploys').hidden)
assert.equal(g('choices').querySelectorAll('input').length,16)
for(const type of [0,1]){
 for(const id of ['49:0','49:1','34:0','34:1'])choose(type,id)
 assert(ploy(type,'34:2').disabled)
 assert.equal(g('limit'+type).textContent,'4 / 4')
 choose(type,'34:0')
 choose(type,'34:2')
}
tab('about')
assert(!g('about').hidden&&g('builder').hidden)
tab('preview')
for(const text of ['Fusion blaster','PATIENT HUNTERS','SAVIOUR PROTOCOLS','Стратегические · 4/4','Тактические · 4/4'])assert(g('sheet').textContent.includes(text),text)
tab('builder')
assert(!g('ploys').hidden)
assert(ploy(0,'49:0').checked&&ploy(1,'34:2').checked)
click('#openRoster')
click('#cart button')
click('#close')
assert(!ploy(0,'49:0'))
assert(ploy(1,'34:2').checked)
assert.equal(g('limit0').textContent,'2 / 4')
assert(g('status').className)
tab('preview')
assert(!g('sheet').textContent.includes('PATIENT HUNTERS'))
tab('builder')
click('#openRoster')
click('#reset')
assert(!modal.open&&g('ployStep').disabled&&!g('operatives').hidden)
assert.equal(g('total').textContent,'0/1000 OP · 0/6 APts')
w.example()
click('#ployStep')
assert.equal(g('choices').querySelectorAll('input:checked').length,0)
choose(0,'49:0')
w.example()
click('#ployStep')
assert(!ploy(0,'49:0').checked)
w.clearCart()
assert.equal(d.teams.length,50)
assert.equal(d.teams.reduce((n,t)=>n+t.units.length,0),469)
assert.equal(release.teams.reduce((n,t)=>n+t.count,0),77302)
assert.equal(release.teams.flatMap(t=>t.units).filter(u=>u.max&&u.points!==u.old).length,36)
for(const z of d.teams)for(const key of ['Strategy Ploys','Firefight Ploys'])assert.equal(z.rules[key].length,4)
console.log('Navigation, roster, weapons and ploys PASS')

async function checkFiles(){
 assert(!w.localStorage.getItem(storageKey))
 assert(g('exportButton').disabled)
 w.go(49)
 click(plus)
 click(plus)
 const weapon=one('#cart select[data-id="49:2:1"]')
 weapon.value='1'
 weapon.dispatchEvent(new w.Event('change'))
 assert(w.localStorage.getItem(storageKey).includes('Fusion blaster'))
 w.change(34,1,1)
 click('#ployStep')
 choose(0,'49:0')
 // Two different teams have a ploy with this same name.
 choose(1,'49:3')
 choose(1,'34:2')
 const text=w.localStorage.getItem(storageKey)
 assert(text.includes('Стратегическая: PATIENT HUNTERS'))
 assert.equal(text.match(/SAVIOUR PROTOCOLS/g).length,2)
 assert(text.includes('- XV26 Infiltrator | Burst cannon\n- XV26 Infiltrator | Fusion blaster'))
 const reload=openSite(text)
 assert.equal(reload.rosterText(),text)
 assert.equal(reload.document.getElementById('count').textContent,'3')
 reload.close()

 // Capture the file that would go to the browser's download manager.
 let blob,download
 w.URL.createObjectURL=file=>{blob=file;return 'blob:test'}
 w.HTMLAnchorElement.prototype.click=function(){download=this.download}
 tab('preview')
 click('#exportButton')
 assert(download.endsWith('.txt'))
 assert(blob.type.startsWith('text/plain'))
 const content=await new Promise((resolve,reject)=>{
  const reader=new w.FileReader()
  reader.onload=()=>resolve(reader.result)
  reader.onerror=reject
  reader.readAsText(blob)
 })
 assert.equal(content,text)
 const notices=[]
 w.alert=msg=>notices.push(msg)
 async function upload(contents,accept=true){
  const input=g('rosterFile')
  const file=new w.File([contents],'отряд.txt',{type:'text/plain'})
  Object.defineProperty(input,'files',{value:[file],configurable:true})
  w.confirm=()=>accept
  input.dispatchEvent(new w.Event('change'))
  for(let tries=0;g('importButton').disabled&&tries<100;tries++)await new Promise(resolve=>setTimeout(resolve,5))
  assert(!g('importButton').disabled)
 }
 w.clearCart()
 assert.equal(w.localStorage.getItem(storageKey),null)
 await upload('\uFEFF'+content.replaceAll('\n','\r\n'))
 assert(!g('preview').hidden)
 assert.equal(w.localStorage.getItem(storageKey),text)
 assert.equal(w.rosterText(),text)
 w.example()
 const previous=w.rosterText()
 await upload(content,false)
 assert.equal(w.rosterText(),previous)
 assert.equal(notices.length,0)
 for(const invalid of [
  '',content.replace('Fusion blaster','Unknown weapon'),content.replace('PATIENT HUNTERS','SLIP AWAY'),
  content.replace('XV26 Infiltrator','Unknown unit'),content.replace('[Pathfinders]','[Unknown team]'),
  content+'Тактическая: SAVIOUR PROTOCOLS',content+'[Farstalker Kinband]',
  content+'Стратегическая: RECON SWEEP\nСтратегическая: SUPPRESSING FIRE\nСтратегическая: BONDED\nСтратегическая: TAKE COVER',
  content+'<script>bad</script>',content+'#'.repeat(256*1024)
 ]){
  await upload(invalid)
  assert(notices.pop())
  assert.equal(w.rosterText(),previous)
  assert.equal(w.localStorage.getItem(storageKey),previous)
 }
 await upload(content)
 assert.equal(w.rosterText(),text)
 w.change(34,1,-1)
 const draft=w.localStorage.getItem(storageKey)
 assert.equal(draft.match(/SAVIOUR PROTOCOLS/g).length,1)
 assert(!draft.includes('[Pathfinders]'))
 const partial=openSite(draft)
 assert.equal(partial.rosterText(),draft)
 partial.close()
 const corrupt=openSite('broken')
 assert(corrupt.document.getElementById('storageWarning').textContent)
 assert.equal(corrupt.localStorage.getItem(storageKey),'broken')
 corrupt.example()
 assert.equal(corrupt.localStorage.getItem(storageKey),previous)
 corrupt.close()
 // Opaque origins in jsdom reject access to localStorage.
 const blocked=new JSDOM(html,{runScripts:'dangerously'}).window
 blocked.example()
 assert(blocked.document.getElementById('storageWarning').textContent)
 assert.equal(blocked.rosterText(),previous)
 blocked.close()
 console.log('TXT round-trip, validation, cancel and localStorage PASS')
}
checkFiles().catch(error=>{console.error(error);process.exitCode=1}).finally(()=>w.close())
