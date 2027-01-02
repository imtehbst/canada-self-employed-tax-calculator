# Checks demos/painting-quote in a real browser: the price against a second calculation, then the buttons and odd input (needs Playwright for Node).
import json,os,random,subprocess,sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
random.seed(5);RT=dict(wall=1.45,coat=.95,ceiling=1.1,base=1.6,door=65,move=45,fix1=10,fix2=30,min=350)
half=lambda x:int(x+.5+1e-9)
def want(rooms,rt,coats,prep):
    wall=ceil=base=door=move=0
    for r in rooms:
        if not r['l'] or not r['w']:continue
        ring=2*r['l']+2*r['w']
        if r['walls']:wall+=max(0,ring*r['h']-20-15)*rt['wall' if coats==2 else 'coat']
        if r['ceiling']:ceil+=r['l']*r['w']*rt['ceiling']
        if r['base']:base+=max(0,ring-3)*rt['base']
        door+=rt['door']*r['door'];move+=rt['move']*r['move']
    t=sum(map(half,(wall,wall*[0,rt['fix1'],rt['fix2']][prep]/100,ceil,base,door,move)))
    return max(t,rt['min']) if t else 0
C=[]
for _ in range(400):
    rooms=[dict(l=random.choice([0,5,12,18.5]),w=random.choice([0,4,10,14]),h=random.choice([0,8,9.5]),**{k:random.random()<.5 for k in('walls','ceiling','base','door','move')}) for _ in range(random.randint(1,4))]
    C.append([rooms,RT if random.random()<.5 else dict(RT,wall=random.choice([0,2]),min=0),random.choice([1,2]),random.choice([0,1,2])])
JS=r"""const {chromium}=require('playwright');(async()=>{const C=JSON.parse(require('fs').readFileSync(0));const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:800}});const bad=[],ok=(v,...w)=>{if(!v)bad.push(w.join(' '))};p.on('pageerror',e=>bad.push(e.message));
await p.goto('file://'+process.cwd()+'/demos/painting-quote/index.html');const got=await p.evaluate(C=>C.map(c=>{const q=quote(...c);return [q.total,q.lines.reduce((n,x)=>n+x[1],0)]}),C);const t=()=>p.textContent('#total');
ok(await t()==='$1,341','sample',await t());await p.fill('.rm[data-i="0"] [data-k=l]','');ok(await t()==='$506','blank length',await t());await p.fill('.rm[data-i="0"] [data-k=l]','18 ft');ok(await t()==='$1,341','18 ft',await t());
await p.fill('.rm[data-i="1"] [data-k=l]',"12'6");await p.locator('.rm[data-i="1"] [data-k=l]').blur();ok(await p.inputValue('.rm[data-i="1"] [data-k=l]')==='12.5','feet and inches');await p.fill('.rm[data-i="1"] [data-k=l]','');ok(/missing a size/.test(await p.textContent('#sum')),'missing size');await p.fill('.rm[data-i="1"] [data-k=l]','12');
await p.click('#add');ok(await p.locator('.rm').count()===3,'add');await p.locator('[data-del]').nth(2).click();ok(await t()==='$1,341','remove',await t());
await p.check('[name=prep][value="2"]');ok(await t()==='$1,700','repairs',await t());await p.check('[name=coats][value="1"]');await p.check('[name=prep][value="0"]');ok(await t()==='$928','one coat',await t());
await p.fill('[data-r=coat]','0');ok(await t()==='$350','minimum',await t());await p.click('#reset');ok(await t()==='$928','sample prices',await t());
for(let i=0;i<9;i++)if(await p.isVisible('#add'))await p.click('#add');ok(await p.locator('.rm').count()===10,'ten rooms at most');ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'wider than the phone');
console.log(JSON.stringify([got,bad]));await b.close()})()"""
g=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip();env=dict(os.environ,NODE_PATH=os.environ.get('NODE_PATH') or g)
r=subprocess.run(['node','-e',JS],input=json.dumps(C),capture_output=True,text=True,env=env)
if r.returncode:sys.exit(r.stderr[-600:])
got,bad=json.loads(r.stdout);bad=['BROWSER '+x for x in bad]
for c,(t,s) in zip(C,got):
    w=want(*c)
    if t!=w or s!=t:bad.append('QUOTE %s not %s, lines %s: %s'%(t,w,s,c))
print(*bad[:12],sep='\n');print(len(C),'quotes, wrong:',len(bad));sys.exit(bool(bad))
