# Checks how typed numbers are read, on ui.js and the front page's own copy, then odd input in a real browser (needs Playwright for Node).
import functools,http.server,json,os,re,subprocess,sys,threading
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
CASES=[('',0),('abc',0),('.',0),('0',0),('45',45),('.5',.5),('$1,234.50',1234.5),('1,234',1234),('1,234,567',1234567),('19 800',19800),('19\u00a0800,25',19800.25),('12,50',12.5),('12,5',12.5),('1234,50',1234.5),('95 m2',95),('11.5 m2',11.5),('120 sq ft',120),('1,000 ft2',1000),('13.6%',13.6),('CA$20',20),('-45',45),('99999999999',1e8)]
bad=0
front=re.search(r'var num=function\(e\).*?(?=\n| //)',open('index.html',encoding='utf-8').read())[0]
for name,src in(('ui.js','var document={addEventListener(){}};'+open('ui.js',encoding='utf-8').read()+';var num=UI.num;'),('index.html',front)):
    got=json.loads(subprocess.run(['node','-e',src+';console.log(JSON.stringify(%s.map(v=>num({value:v}))))'%json.dumps([c[0] for c in CASES])],capture_output=True,text=True,check=True).stdout)
    for (t,w),g in zip(CASES,got):
        if g!=w:bad+=1;print('NUMBER',name,repr(t),g,'not',w)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet);threading.Thread(target=srv.serve_forever,daemon=True).start()
# Page, what is typed or picked, element, what it should show
B=[('home-office/',{'#ws':'11.5 m2','#hs':'95 m2'},'#tb tr:first-child td','12.1%'),('home-office/',{'u':'s','#hr':'0'},'#ans','Type in your hours and days to see your claim.'),('home-office/',{'u':'s','#hr':'25'},'#ans','Check your hours and days.'),
 ('home-office/',{'#ws':'1200'},'#sub',"The workspace can't be bigger than the whole home."),('home-office/',{'#ni':'-5000'},'#ans','You can claim about $0 this year.'),('home-office/',{'#rt':'1234,50'},'#tb tr:nth-child(2) td','$3,735'),
 ('reseller-profit/',{'#price':''},'#pro','-'),('reseller-profit/',{'#price':'1234,50'},'#price','1,234.50'),('reseller-profit/',{'#price':'45,00'},'#pro','$19.65'),('',{'#inc':'95 000 $'},'#inc','95,000'),
 ('',{'#inc':'10000','#exp':'20000','#job':'70000'},'#ans','This loss could lower the tax on your job by about $2,965.'),('',{'#inc':'10000','#exp':'20000'},'#ans','The business lost $10,000, so there is no tax on it.'),('',{'#inc':'10000','#exp':'20000'},'#net','-$10,000'),('',{'#inc':'0','#exp':'5000'},'#ans','The business lost $5,000, so there is no tax on it.'),('',{'#inc':'10000','#exp':'20000','#job':'15000'},'#sub',"It comes off your job pay before tax is worked out. Home office costs can't make a loss or add to one."),
 ('',{'#inc':'','#exp':'9000'},'#ans','Type in your business income to see what to set aside.'),('',{'y':'2027'},'#due','The 2026 federal budget proposed May 15, 2028 as the date to both pay and file for 2027. Until that is law, the dates are April 30 to pay and June 15 to file. Spread over 12 months, that is $939 a month.'),('rental-income/',{'y':'2027','#rent':''},'#due','The 2026 federal budget proposed moving the 2027 due date to May 15, 2028. Until that is law, your return and any payment are due April 30, 2028. '),('',{},'#due','Payment for 2026 is due April 30, 2027. File by June 15, 2027. Spread over 12 months, that is $958 a month.'),
 ('rental-income/',{'#rent':''},'#ans','Type in your rent and your share to see the tax.'),('rental-income/',{'#rent':'18000','#mi':'16000','#exp':'7000'},'#tot','-$1,483'),
 ('vehicle-expenses/',{'#pr':'0'},'#sub',"At this profit, it doesn't change your income tax or CPP."),
 ('gst-hst-quick-method/',{'k':'g'},'#sub','Before income tax, for a full year in Ontario. But your costs are under 40% of your sales, so the goods rate may not be for you. Check Services too.'),('cra-mileage-rate/',{'#rt':''},'#rt',''),
 ('gst-hst-quick-method/',{'k':'g','#s':'1001','#c':'400.4'},'#sub','Before income tax, for a full year in Ontario.'),('gst-hst-quick-method/',{'k':'g','#s':'80000','#c':'32000'},'#sub','Before income tax, for a full year in Ontario.'),('gst-hst-quick-method/',{'k':'g','#s':'80000','#c':'31999.99'},'#sub','Before income tax, for a full year in Ontario. But your costs are under 40% of your sales, so the goods rate may not be for you. Check Services too.'),
 ('vehicle-expenses/',{'#tk':''},'#ans','Type in your kilometres to see your claim.'),('home-office/',{'#ni':''},'#ni',''),('reseller-profit/',{'#cost':''},'#cost',''),('',{'#inc':'0','#exp':'5000.5'},'#net','-$5,001'),
 ('gst-hst-registration/',{'#l':'8107'},'#from','February 1, 2027'),('gst-hst-registration/',{'#l':'8107'},'#n','If your first sale is that day, register by March 2, 2027. If you sell more than $30,000 in the next quarter before February 1, 2027, it starts on the sale that takes you over.'),
 ('gst-hst-registration/',{'#s3':'30000','#s2':'0','#s1':'0','#s0':'0'},'#ans',"Not yet. You're under the limit."),('gst-hst-registration/',{'#s3':'30001'},'#sub','You sold more than $30,000 in one quarter.'),('gst-hst-registration/',{'k':'t'},'#ans','Yes, from your first ride.'),
 ('cra-mileage-rate/',{},'#sub','That is for 500 km of work driving in 2027.'),('cra-mileage-rate/',{'y':'2025','#km':'6000'},'#ans','At the CRA rate, this claim pays $4,260.00.'),('cra-mileage-rate/',{'y':'2025','t':'YT','#km':'6000'},'#ans','At the CRA rate, this claim pays $4,500.00.'),('cra-mileage-rate/',{'y':'2026'},'#ans','At the CRA rate, this claim pays $365.00.'),
 ('tax-instalments/',{},'#ans','You may have to pay about $2,818 on each of 4 dates.'),('tax-instalments/',{},'#sub','That is based on your 2027 estimate. Based on 2026, it would be $4,093.'),('tax-instalments/',{'#b':'90000'},'#ans','You may have to pay about $4,093 on each of 4 dates.'),('tax-instalments/',{'#b':'90000'},'#sub','That is based on your 2026 tax and CPP.'),
 ('tax-instalments/',{'#b':'20000'},'#ans',"You likely don't have to pay instalments for 2027."),('tax-instalments/',{'#a':'-5000'},'#sub','Your net tax owing was $3,000 or less for both 2026 and 2025.'),('tax-instalments/',{'#a':'-5000'},'#a','0'),('tax-instalments/',{'#a':''},'#ans','Type in your profit for both years.'),('tax-instalments/',{'#b':'abc'},'#ans','Type in your profit for both years.'),('tax-instalments/',{'#a':'0','#b':'0'},'#ans',"You likely don't have to pay instalments for 2027."),('tax-instalments/',{'#a':'0','#b':'0'},'#n1|shown','none'),
 ('tax-instalments/',{},'#q|shown','none'),('tax-instalments/',{'#a':'20000'},'#q|shown','block'),('tax-instalments/',{'#a':'0','z':'y'},'#ans','Your instalments for 2027 can likely be $0.'),('tax-instalments/',{},'#rc|shown','none'),('tax-instalments/',{'#r':'3000'},'#tp tr:nth-child(3) td:last-child','$5,186'),('tax-instalments/',{'#r':'3000'},'#tp tr:last-child td:last-child','$16,372'),('tax-instalments/',{'#r':'20000'},'#tp tr:nth-child(4) td:last-child','$0'),('tax-instalments/',{'#jb':'60000','#ja':'60000'},'#tb tr:last-child td:last-child','$17,121')]
# The line under the answer on the $30,000 page: register first and the GST/HST tracker on a Yes, the T2125 workbook otherwise
YES,NO=('block','none'),('none','block')
for put,want in(({'k':'t'},YES),({'#s3':'30001'},YES),({},YES),({'#s3':'1000'},NO),({'#s3':'30000','#s2':'0','#s1':'0','#s0':'0'},NO),({'#s3':'','#s2':'','#s1':'','#s0':''},NO),({'k':'t','#s3':'0'},YES)):B+=[('gst-hst-registration/',put,'#yes|shown',want[0]),('gst-hst-registration/',put,'#no|shown',want[1])]
JS='''const {chromium}=require('playwright');const [url,cases,edits]=JSON.parse(require('fs').readFileSync(0));(async()=>{const b=await chromium.launch(),p=await b.newPage(),out=[];p.on('pageerror',e=>out.push('ERROR '+e));await p.addInitScript(()=>sessionStorage.clear()); // each case starts fresh
for(const [page,put,el] of cases){await p.goto(url+page);for(const k in put)k[0]==='#'?await (k==='#l'?p.selectOption(k,put[k]):p.fill(k,put[k])):await p.check(`[name="${k}"][value="${put[k]}"]`,{force:true});await p.evaluate(()=>document.activeElement.blur());const [q,shown]=el.split('|');out.push(await p.$eval(q,(e,s)=>s?getComputedStyle(e).display:e.value??e.textContent,shown))}
for(const [page,el,start,keys] of edits){await p.goto(url+page);await p.fill(el,start);for(const k of keys)await p.press(el,k);await p.press(el,'Tab');out.push(await p.inputValue(el))}
console.log(JSON.stringify(out));await b.close()})()'''
# Editing a number that already has a thousands comma: page, field, start, keys, what it should become
E=[(p,f,'60,000',k,w) for p,f in(('','#inc'),('rental-income/','#rent'),('gst-hst-quick-method/','#s'),('gst-hst-registration/','#s3'),('vehicle-expenses/','#fu'),('home-office/','#rt'),('reseller-profit/','#price'))
   for k,w in((['End','Backspace'],'6,000'),(['End','Backspace','Backspace','5'],'6,005'),(['Home','ArrowRight','Delete'],'6,000'),(['End','Shift+ArrowLeft','Shift+ArrowLeft','Shift+ArrowLeft','5'],'605'),(['Control+A','1','2',',','5'],'12.5'))]
root=subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()
env={**os.environ,'NODE_PATH':root}
seen=0
if subprocess.run(['node','-e',"require.resolve('playwright')"],env=env,capture_output=True).returncode:print('Browser part skipped: Playwright is not installed')
else:
    r=subprocess.run(['node','-e',JS],input=json.dumps([f'http://127.0.0.1:{srv.server_port}/',B,E]),capture_output=True,text=True,env=env)
    got=json.loads(r.stdout) if r.returncode==0 else [r.stderr[-300:]];seen=len(B)+len(E)
    if len(got)!=seen:bad+=1;print('BROWSER',got)
    for (page,put,el,want),g in zip(B,got):
        if g!=want:bad+=1;print('PAGE',page or 'index',put,el,repr(g),'not',repr(want))
    for (page,el,start,keys,want),g in zip(E,got[len(B):]):
        if not (g==want or (want=='12.5' and g=='12.50')):bad+=1;print('EDIT',page or 'index',start,keys,repr(g),'not',want)
    # phone.js: numbers kept on refresh in this tab only, Start over, and the answer strip
    JS2="""const {chromium}=require('playwright');const url=require('fs').readFileSync(0)+'';(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:375,height:667},hasTouch:true,isMobile:true}),bad=[];let p=await c.newPage();p.on('pageerror',e=>bad.push('ERROR '+e));
const ok=(x,...w)=>{if(!x)bad.push(w.join(' '))},ans=()=>p.textContent('#ans'),strip=()=>p.isVisible('.peek');
for(const [page,el] of [['','#inc'],['rental-income/','#rent'],['gst-hst-quick-method/','#s'],['gst-hst-registration/','#s3'],['vehicle-expenses/','#fu'],['home-office/','#rt'],['reseller-profit/','#price'],['cra-mileage-rate/','#km'],['tax-instalments/','#b']]){
 await p.goto(url+page);const first=await ans();ok(await strip(),page,'no strip at the top');ok(await p.textContent('.peek')==='Example: '+first,page,'sample answer not marked');ok(!await p.isVisible('.again'),page,'Start over shown early');
 await p.fill(el,'31234');const typed=await ans();ok(typed!==first,page,'answer did not change');ok(await p.textContent('.peek')===typed,page,'strip text');
 await p.reload();ok(await ans()===typed&&await p.textContent('.peek')===typed,page,'not kept on refresh');
 const q=await c.newPage();await q.goto(url+page);ok(await q.textContent('#ans')===first,page,'kept in another tab');await q.close();
 for(const e of await p.$$('form input[inputmode]:visible,form select:visible')){await e.focus();const r=await p.evaluate(()=>{const r=document.activeElement.getBoundingClientRect(),s=document.querySelector('.peek').getBoundingClientRect();return !s.height||r.bottom<=s.top});ok(r,page,'strip covers',await e.getAttribute('id'))}
 await p.evaluate(()=>{document.activeElement.blur();scrollTo(0,0)});await p.waitForTimeout(60);await p.tap('.peek');await p.waitForTimeout(60);ok(!await strip(),page,'strip over the answer');ok(await p.evaluate(()=>{const r=document.getElementById('ans').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}),page,'tap did not show the answer');
 await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(60);ok(await strip(),page,'strip did not come back');await p.evaluate(()=>scrollTo(0,1e6));await p.waitForTimeout(60);ok(!await strip(),page,'strip at the end of the page');
 await Promise.all([p.waitForNavigation(),p.click('.again button')]);ok(await ans()===first,page,'Start over');ok(await p.evaluate(()=>sessionStorage.length)===0,page,'still stored');}
await p.goto(url+'reseller-profit/');await p.selectOption('#pl','etsy');await p.fill('#x-trans','9');await p.selectOption('#pl','ebay');await p.fill('#x-fvf','20');const t=await ans();await p.reload();ok(await ans()===t&&await p.inputValue('#x-fvf')==='20','fees not kept');await p.selectOption('#pl','etsy');ok(await p.inputValue('#x-trans')==='9','fees for another place not kept');
await p.goto(url+'gst-hst-registration/');await p.evaluate(()=>sessionStorage.setItem('v:'+location.pathname,'{"l":"5"}'));await p.reload();ok(/2026|2027|20[3-9]/.test(await p.textContent('#l3')),'old quarter');
await p.setViewportSize({width:1280,height:800});ok(!await strip(),'strip on a wide screen');console.log(JSON.stringify(bad));await b.close()})()"""
    r=subprocess.run(['node','-e',JS2],input=f'http://127.0.0.1:{srv.server_port}/',capture_output=True,text=True,env=env)
    for g in json.loads(r.stdout) if r.returncode==0 else [r.stderr[-500:]]:bad+=1;print('PHONE',g)
print(2*len(CASES)+seen,'typed inputs, wrong:',bad);sys.exit(bool(bad))
