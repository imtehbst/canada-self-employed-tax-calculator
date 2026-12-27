# Checks how typed numbers are read, on ui.js and the front page's own copy, then odd input in a real browser (needs Playwright for Node).
import functools,http.server,json,os,re,subprocess,sys,threading
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
CASES=[('',0),('abc',0),('.',0),('0',0),('45',45),('.5',.5),('$1,234.50',1234.5),('1,234',1234),('1,234,567',1234567),('19 800',19800),('19\u00a0800,25',19800.25),('12,50',12.5),('12,5',12.5),('1234,50',1234.5),('95 m2',95),('11.5 m2',11.5),('120 sq ft',120),('1,000 ft2',1000),('13.6%',13.6),('CA$20',20),('-45',45),('99999999999',1e8)]
bad=0
front=re.search(r'var num=function\(e\).*?(?=\n| //)',open('index.html',encoding='utf-8').read())[0]
for name,src in(('ui.js',open('ui.js',encoding='utf-8').read()+';var num=UI.num;'),('index.html',front)):
    got=json.loads(subprocess.run(['node','-e',src+';console.log(JSON.stringify(%s.map(v=>num({value:v}))))'%json.dumps([c[0] for c in CASES])],capture_output=True,text=True,check=True).stdout)
    for (t,w),g in zip(CASES,got):
        if g!=w:bad+=1;print('NUMBER',name,repr(t),g,'not',w)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet);threading.Thread(target=srv.serve_forever,daemon=True).start()
# Page, what is typed or picked, element, what it should show
B=[('home-office/',{'#ws':'11.5 m2','#hs':'95 m2'},'#tb tr:first-child td','12.1%'),('home-office/',{'u':'s','#hr':'0'},'#ans','Type in your hours and days to see your claim.'),('home-office/',{'u':'s','#hr':'25'},'#ans','Check your hours and days.'),
 ('home-office/',{'#ws':'1200'},'#sub',"The workspace can't be bigger than the whole home."),('home-office/',{'#ni':'-5000'},'#ans','You can claim about $0 this year.'),('home-office/',{'#rt':'1234,50'},'#tb tr:nth-child(2) td','$3,735'),
 ('reseller-profit/',{'#price':''},'#pro','-'),('reseller-profit/',{'#price':'1234,50'},'#price','1,234.50'),('reseller-profit/',{'#price':'45,00'},'#pro','$19.65'),('',{'#inc':'95 000 $'},'#inc','95,000')]
JS='''const {chromium}=require('playwright');const [url,cases]=JSON.parse(require('fs').readFileSync(0));(async()=>{const b=await chromium.launch(),p=await b.newPage(),out=[];p.on('pageerror',e=>out.push('ERROR '+e));
for(const [page,put,el] of cases){await p.goto(url+page);for(const k in put)k[0]==='#'?await p.fill(k,put[k]):await p.check(`[name="${k}"][value="${put[k]}"]`,{force:true});await p.evaluate(()=>document.activeElement.blur());out.push(await p.$eval(el,e=>e.value??e.textContent))}
console.log(JSON.stringify(out));await b.close()})()'''
root=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()
env={**os.environ,'NODE_PATH':root}
seen=0
if subprocess.run(['node','-e',"require.resolve('playwright')"],env=env,capture_output=True).returncode:print('Browser part skipped: Playwright is not installed')
else:
    r=subprocess.run(['node','-e',JS],input=json.dumps([f'http://127.0.0.1:{srv.server_port}/',B]),capture_output=True,text=True,env=env)
    got=json.loads(r.stdout) if r.returncode==0 else [r.stderr[-300:]];seen=len(B)
    if len(got)!=len(B):bad+=1;print('BROWSER',got)
    for (page,put,el,want),g in zip(B,got):
        if g!=want:bad+=1;print('PAGE',page or 'index',put,el,repr(g),'not',repr(want))
print(2*len(CASES)+seen,'typed inputs, wrong:',bad);sys.exit(bool(bad))
