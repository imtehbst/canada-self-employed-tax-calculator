# Checks the rental, GST/HST, vehicle, home office and reseller maths against separately written versions, and the CRA figures behind them.
import datetime,json,subprocess,random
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
A=[[2025,'ON',6000],[2025,'YT',6000],[2026,'ON',4000],[2026,'ON',6000],[2026,'NU',6000],[2027,'BC',12000],[2027,'YT',5000]]
for got,want in zip(js('c.allowance(...x).max',A),[3600+660,3800+700,2920,3650+670,3850+710,3850+4970,4050]):
    if abs(got-want)>.01:bad+=1;print('KM',got,want)
V=[[5000,20000,4000,6000,50],[0,0,1000,0,20],[100,100,900,100,0]]
for got,want in zip(js('c.vehicle(...x).claim',V),[(4000+4255.9)/4+50,20,1000]):
    if abs(got-want)>.01:bad+=1;print('VEH',got,want)
# Home office: the CRA's daycare example ($604.16, 5 days in 7), then exact fractions with the rule split into its cases.
from fractions import Fraction as F
H=[[35,100,10,365*5/7,5800,20000,0]]+[[random.choice([0,80,120,200]),random.choice([0,120,900,1500]),random.choice([0,7.5,8,24,30]),random.choice([0,130,260,365,400]),random.choice([0,3000,22300,40000]),random.choice([-4000,0,900,2500,60000]),random.choice([0,0,450,3000])] for _ in range(300)]
hr=js('c.homeOffice(...x)',H)
if abs(hr[0]['claim']-604.16)>.01:bad+=1;print('HOME CRA',hr[0])
for (a,h,hh,dd,c,n,cf),o in zip(H,hr):
    a,h,hh,dd,c,n,cf=map(F,(a,h,hh,dd,c,n,cf));part=F(0) if h==0 else F(1) if a>=h else a/h
    if hh<24:part*=hh/24
    if dd<365:part*=dd/365
    have=c*part+cf;claim=F(0) if n<=0 else n if have>n else have
    if abs(o['share']-part)>1e-9 or abs(o['claim']-claim)>.001 or abs(o['next']-(have-claim))>.001 or (n>=0 and n-F(o['claim'])<-.001):bad+=1;print('HOME',a,h,hh,dd,c,n,cf,o)
# Reseller: fees written out by hand for each place in whole cents, then the lowest price found by trying every cent.
from decimal import Decimal as D,ROUND_HALF_UP
def c2(x):return x.quantize(D('.01'),ROUND_HALF_UP)
def profit(pl,price,inn,cost,out,other,bt,ft,ch={}):
    price,inn,cost,out,other,bt,ft=[D(str(x)) for x in(price,inn,cost,out,other,bt,ft)];g=lambda k,d:D(str(ch.get(k,d)))/100
    if pl in('poshmark','local'):inn=out=D(0)
    sale=price+inn;total=sale+c2(sale*bt/100);plain=taxed=D(0)
    if pl=='ebay':taxed=c2(total*g('fvf','13.6'))+(D('.4') if total>10 else D('.3'))+c2(total*g('ad',0))
    if pl=='poshmark':plain=c2(price*g('fee',20)) if price>=20 else D('3.95')
    if pl=='etsy':plain=c2(sale*g('trans','6.5'))+c2(total*g('pay',3))+D('.25');taxed=c2(sale*g('reg','.5'))+D('.28')+c2(total*g('ad',0))
    if pl=='other':plain=c2(sale*g('ownpct',0))+g('own',0)*100
    if pl=='local':plain=g('own',0)*100
    return sale-plain-taxed-c2(taxed*ft/100)-out-cost-other
KEYS='price postIn cost postOut other buyerTax feeTax'.split();L=['ebay','poshmark','etsy','local','other']
def case(pl,v,ch):return [pl,dict(zip(KEYS,v)),ch]
R=[]
for pl in L:
    for _ in range(120):
        v=[random.choice([5,8.5,9.99,10,19.99,20,45,random.randint(100,90000)/100]),random.choice([0,0,12,17.35]),random.randint(0,4000)/100,random.choice([0,9.8,14]),random.choice([0,1,2.25]),random.choice([0,5,13,15]),random.choice([5,13,15])]
        R.append((pl,v,random.choice([{},{'ad':5,'fvf':15.3,'fee':18,'pay':4,'ownpct':12,'own':1.5}])))
for (pl,v,ch),o in zip(R,js('c.resale(...x)',[case(*r) for r in R])):
    w=float(profit(pl,*v,ch))
    if abs(o['profit']-w)>.001 or abs(o['sale']-o['fees']-o['postOut']-o['cost']-o['other']-o['profit'])>.001:bad+=1;print('RESALE',pl,v,ch,o,w)
S=[(pl,v,ch,t) for pl,v,ch in R[::4] for t in(0,20)]
for (pl,v,ch,t),got in zip(S,js('c.priceFor(x[0],x[1],x[3],x[2])',[case(p,v,ch)+[t] for p,v,ch,t in S])):
    want=next(n/100 for n in range(1,20000) if profit(pl,n/100,*v[1:],ch)>=t)
    if got is None or abs(got-want)>.001:bad+=1;print('PRICE',pl,v,ch,t,got,want)
# eBay.ca's own example total: $452 with 13% HST. 13.6% of $452 is $61.47, plus the $0.40 order fee.
E=js('c.resale(...x)',[case('ebay',[400,0,0,0,0,13,0],{}),case('ebay',[100,0,0,0,0,0,0],{'fvf':100})])
if abs(E[0]['fee']-61.87)>.001:bad+=1;print('EBAY',E[0])
if js('c.priceFor(x[0],x[1],20,x[2])',[case('ebay',[100,0,0,0,0,0,0],{'fvf':100})])!=[None]:bad+=1;print('NO PRICE')
# The $30,000 limit, worked out another way: walk the quarters with real dates.
def start(s,y,q):
    qs=[((y*4+q-1-3+i)//4,(y*4+q-1-3+i)%4+1) for i in range(4)]
    for i,(a,b) in enumerate(qs):
        if s[i]>30000:return ['one',[a,b],None]
        if sum(s[:i+1])>30000:
            end=datetime.date(a+(b==4),b*3%12+1,1);nxt=(end+datetime.timedelta(32)).replace(day=1);return ['four',[a,b],[nxt.year,nxt.month-1,1]]
    return ['',None,None]
W=[([5000,7000,9000,12000],2026,4),([0,0,0,30000],2026,4),([0,0,0,30000.01],2026,4),([7500]*4,2027,1),([10000,10000,10000,.01],2027,2),([30001,0,0,0],2027,3),([20000,20000,31000,0],2026,3)]+[([random.choice([0,2500,7500,10000,29999,30000,random.randint(0,40000)]) for _ in range(4)],random.choice([2025,2026,2027]),random.randint(1,4)) for _ in range(300)]
for (s,y,q),o in zip(W,js('c.gstStart(x[0],x[1])',[[s,[y,q]] for s,y,q in W])):
    if [o['how'],o.get('q'),o.get('from')]!=start(s,y,q) or abs(o['room']-max(0,30000-sum(s[1:])))>.001:bad+=1;print('LIMIT',s,y,q,o,start(s,y,q))
# Instalments: the Act's words in exact fractions. 156(1)(a) is a quarter of a year's total. 156(1)(b) is half of what last year's total has over half the total two years back.
N=[[3000,0,3001,0,False,0],[3001,0,3000,9000,True,0],[3000.01,0,3000.01,0,False,0],[0,0,9000,4000,True,100],[9000,4000,9000,4000,False,9000]]+[[random.choice([0,2999,3000,random.randint(0,40000)]),random.randint(0,9700),random.choice([0,3000,3001,random.randint(0,40000)]),random.randint(0,9700),random.choice([True,False]),random.choice([0,random.randint(1,12000)])] for _ in range(300)]
for (a,ca,b,cb,z,first),o in zip(N,js('c.instalments(...x)',N)):
    last,this,two=F(a)+ca,F(b)+cb,F(first)*4;rest=max(F(0),last-two/2)/2;over=[y for y,t in(('now',b),('last',a)) if t>3000]+(['before'] if z else [])
    if o['need']!=('now' in over and len(over)>1) or any(abs(o[k]-w)>.001 for k,w in(('prior',last/4),('current',this/4),('rest',rest))):bad+=1;print('INSTALMENT',a,ca,b,cb,z,first,o)
print(len(N)+len(C)+len(Q)+len(W)+len(A)+len(V)+len(H)+len(R)+len(S)+2,'cases, wrong:',bad)
