# Checks the rental, GST/HST and vehicle maths against separately written versions, and the CRA figures behind them.
import json,subprocess,random
def js(expr,cases):
    s="const c=require('./calc.js');console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0)).map(x=>%s)))"%expr
    return json.loads(subprocess.run(['node','-e',s],input=json.dumps(cases),capture_output=True,text=True,check=True).stdout)
random.seed(7);bad=0
PR='AB BC MB NB NL NS NT NU ON PE SK YT'.split()
# Rental: extra tax must equal the tax on the same amount as a wage-free top-up, never exceed the top rate, and never add CPP.
C=[[y,p,random.randint(-30000,90000),random.choice([0,15000,45000,70000,120000,260000])] for y in(2026,2027) for p in PR for _ in range(20)]
for (y,p,n,j),o,w,b in zip(C,js('c.rental(...x)',C),js('c.total(x[0],x[1],0,x[3],x[2])',C),js('c.total(x[0],x[1],0,x[3])',C)):
    ok=abs(o['fed']+o['prov']-(w['fed']+w['prov']-b['fed']-b['prov']))<.01 and w['cpp']==0 and abs(w['taxable']-max(0,b['taxable']+n))<.01 and (o['total']>=-.01 if n>0 else o['total']<=.01) and abs(o['total'])<=.62*abs(n)+.01
    if not ok:bad+=1;print('RENTAL',y,p,n,j,o)
# Quick Method: rates from the regulation's shape, rate/(100+rate) of tax-included sales as the regular ceiling.
G={'ON':(13,8.8,4.4),'NS':(14,9.4,4.7),'NB':(15,10,5),'NL':(15,10,5),'PE':(15,10,5)}
Q=[[p,g,random.choice([0,9000,26000,80000,250000]),random.choice([0,3000,20000,60000])] for p in PR for g in(True,False) for _ in range(8)]
for (p,g,s,c),o in zip(Q,js('c.quick(...x)',Q)):
    t,a,b=G.get(p,(5,3.6,1.8));inc=s+s*t/100;q=inc*(b if g else a)/100-min(inc,30000)/100
    if abs(o['regular']-(s-c)*t/100)>.01 or abs(o['quick']-q)>.01:bad+=1;print('QUICK',p,g,s,c,o)
    if s:
        be=js('c.quick(...x)',[[p,g,s,o['breakeven']]])[0]
        if abs(be['regular']-be['quick'])>.01:bad+=1;print('BREAKEVEN',p,g,s,o)
# Allowance and vehicle
A=[[2026,'ON',4000],[2026,'ON',6000],[2026,'NU',6000],[2027,'BC',12000],[2027,'YT',5000]]
for got,want in zip(js('c.allowance(...x).max',A),[2920,3650+670,3850+710,3850+4970,4050]):
    if abs(got-want)>.01:bad+=1;print('KM',got,want)
V=[[5000,20000,4000,6000,50],[0,0,1000,0,20],[100,100,900,100,0]]
for got,want in zip(js('c.vehicle(...x).claim',V),[(4000+4255.9)/4+50,20,1000]):
    if abs(got-want)>.01:bad+=1;print('VEH',got,want)
print(len(C)+len(Q)+len(A)+len(V),'cases, wrong:',bad)
