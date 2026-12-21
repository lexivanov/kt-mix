const fs=require('fs'),assert=require('assert'),{JSDOM}=require('jsdom'),w=new JSDOM(fs.readFileSync('../index.html','utf8'),{runScripts:'dangerously'}).window,g=x=>w.document.getElementById(x),d=JSON.parse(g('data').textContent)
assert.deepEqual(d,JSON.parse(fs.readFileSync('../KT-Mix-DATA.json')))
for(let b of g('presets').children){b.click();console.log(b.textContent,g('total').textContent);assert(g('total').textContent.startsWith('1000/'));assert(!g('status').className)}
let label=id=>g('carePanel').querySelector('[value="'+id+'"][type=checkbox]').parentElement.textContent
assert(label('43:6:0').includes('Лечение и спасение'));assert(label('43:1:0').includes('Нужен ремонт'));assert(label('49:2:0').includes('Лечение и спасение'))
g('presets').children[1].click();console.log(label('0:5:0'))
w.demo('9.4 11.4 1.6 0.5 0.4');w.change(0,4,1);let change=v=>{let s=g('carePanel').querySelector('select');s.value=v;s.dispatchEvent(new w.Event('change'))}
change('1:6:0');assert(label('0:5:0').includes('Нужен медик'));change('9:4:0')
g('carePanel').querySelector('input[value="0:4:1"]').click();change('11:4:0');assert(label('0:4:1').includes('закрыта'));assert(label('0:4:0').includes('Лечение'));w.removeOne(0,4,0);assert(label('0:4:0').includes('закрыта'))
g('carePanel').querySelector('button').click();assert(label('0:4:0').includes('Лечение'))
for(let b of g('lab').querySelectorAll('button')){b.click();assert(g('active').querySelector('details'))}
for(let i=0;i<d.teams.length;i++)for(let k of ['cheap','expensive']){w.load(i,k);assert(g('total').textContent.startsWith(d.teams[i][k=='cheap'?'lo':'hi']+'/'))}
console.log('PASS')
w.example();assert(g('total').textContent.includes('1000/1000 OP · 6/6 APts'));g('diff').querySelector('button').click();console.log(g('diff').textContent.slice(0,200))
Object.values(d.stress.after.results).forEach((rows,t)=>rows.forEach((x,k)=>{
 w.loadStress(t,k);assert.equal(g('total').textContent,x.op+'/1000 OP · '+x.ap+'/6 APts');assert(!g('status').className,g('status').textContent)
}))
console.log('72 loads PASS')
