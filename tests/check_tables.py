# The worked answers printed in the pages come from calc.js. This rebuilds each one and compares it with the page.
# After a rate change, run it with --write to put the new figures in, then read the sentences around them again.
import json,re,subprocess,sys
PR=[('Alberta','AB'),('British Columbia','BC'),('Manitoba','MB'),('New Brunswick','NB'),('Newfoundland and Labrador','NL'),('Northwest Territories','NT'),('Nova Scotia','NS'),('Nunavut','NU'),('Ontario','ON'),('Prince Edward Island','PE'),('Saskatchewan','SK'),('Yukon','YT')]
def js(fn,*a):
    s="const c=require('./calc.js');console.log(JSON.stringify(c[process.argv[1]](...JSON.parse(process.argv[2]))))"
    return json.loads(subprocess.run(['node','-e',s,fn,json.dumps(a)],capture_output=True,text=True,check=True).stdout)
def r(n): return int(n+.5) if n>=0 else -int(-n+.5)
def d(n): return ('-' if r(n)<0 else '')+'${:,}'.format(abs(r(n)))
def pc(x): return '%d%%'%r(x*100)
def table(head,rows):
    row=lambda t,c:'<tr>%s%s</tr>'%(t,''.join('<td>%s</td>'%x for x in c))
    return '<div class="wide"><table class="rates"><thead>'+row('<th>%s</th>'%head[0],head[1:])+'</thead><tbody>\n'+'\n'.join(row('<th scope="row">%s</th>'%x[0],x[1:]) for x in rows)+'</tbody></table></div>'
G={}
# Self-employed tax
P=[30000,50000,100000];E={(p,n):js('estimate',2026,p,n,0,0) for _,p in PR for n in P};o=E['ON',50000]
lo,hi=[[f(E[p,n]['rate'] for _,p in PR) for n in P] for f in(min,max)]
G['index.html','answer']='<p>On $50,000 of profit in Ontario in 2026, with no other income, set aside about %s. That is %s of the profit: %s income tax and %s CPP.</p>\n<p>Depending on where you live, it is %s to %s of a $30,000 profit, %s to %s of $50,000, and %s to %s of $100,000. The share goes up as you earn more.</p>'%((d(o['total']),pc(o['rate']),d(r(o['total'])-r(o['cpp'])),d(o['cpp']))+tuple(pc(x) for q in zip(lo,hi) for x in q))
G['index.html','table']=table(['2026 profit']+[d(n) for n in P],[[n]+[d(E[p,x]['total']) for x in P] for n,p in PR])
N=[20000,40000,60000,80000,100000,150000];I=[js('estimate',2026,'ON',n,0,0) for n in N];k=[js('estimate',2026,'ON',n,0,0)['cpp'] for n in(84000,85000,150000)]
assert k[0]<k[1]==k[2]
G['index.html','income']=table(['2026 profit','Income tax','CPP','Set aside'],[[d(n),d(r(x['total'])-r(x['cpp'])),d(x['cpp']),d(x['total'])] for n,x in zip(N,I)])+'\n<p style="margin-top:1rem">CPP is the same in every province and territory covered here. For 2026 it stops going up at $85,000 of profit, where it is %s.</p>'%d(k[1])
s=js('estimate',2026,'ON',20000,0,60000);z=js('estimate',2026,'ON',20000,0,0)
G['index.html','side']='<p>A full-time job usually uses up your tax-free amount, so side income is taxed from the first dollar, often at a higher rate. In Ontario, $20,000 of profit on top of a $60,000 job means setting aside about %s for 2026. With no job, the same $20,000 would take about %s.</p>'%(d(s['total']),d(z['total']))
# Rental
J=[50000,70000,100000];o=js('rental',2026,'ON',10000,70000)
G['rental-income/index.html','answer']='<p>In Ontario, $10,000 of net rental income on top of a $70,000 job adds about %s of tax for 2026: %s federal and %s provincial. That is %s of what the rental makes after expenses.</p>'%(d(o['total']),d(o['fed']),d(o['prov']),pc(o['total']/1e4))
G['rental-income/index.html','table']=table(['Job pay']+[d(n) for n in J],[[n]+[d(js('rental',2026,p,10000,x)['total']) for x in J] for n,p in PR])
# Quick Method
g=[('Alberta, BC, Manitoba, Saskatchewan and the territories (5%)','AB'),('Ontario (13%)','ON'),('Nova Scotia (14%)','NS'),('New Brunswick, Newfoundland and Labrador, PEI (15%)','NB')]
o=js('quick','ON',False,80000,10000)
G['gst-hst-quick-method/index.html','rates']=table(['Where your business is','Services','Goods'],[[n]+['%.1f%%'%(js('quick',p,k,1,0)['rate']*100) for k in(False,True)] for n,p in g])
G['gst-hst-quick-method/index.html','answer']='<p>Take a service business in Ontario with $80,000 of sales and $10,000 of costs, both before tax. It collects %s of HST. With the regular method, it takes off the %s it paid on costs and sends %s.</p>\n<p>With the Quick Method, it sends %.1f%% of %s, less a %s credit. That comes to %s, so the Quick Method costs %s less before income tax.</p>'%(d(o['collected']),d(o['itc']),d(o['regular']),o['rate']*100,d(o['sales']),d(o['credit']),d(o['quick']),d(o['regular']-o['quick']))
q=[(n,js('quick',p,False,80000,10000)) for n,p in g]
G['gst-hst-quick-method/index.html','table']=table(['The same business in','Regular','Quick'],[[n,d(x['regular']),d(x['quick'])] for n,x in q])
# Vehicle
A={(y,p,k):js('allowance',y,p,k) for y in(2026,2027) for p in('ON','YT') for k in(1000,5000,10000,20000)}
c=lambda x:'%d¢'%r(x*100)
G['vehicle-expenses/index.html','rates']=table(['Where you drive','2026','2027'],[[w+t]+[c(A[y,p,1000][h]) for y in(2026,2027)] for w,p in(('Provinces, ','ON'),('Territories, ','YT')) for t,h in(('first 5,000 km','hi'),('after that','lo'))])
G['vehicle-expenses/index.html','table']=table(['Work driving, in a province','2026','2027'],[['{:,} km'.format(k)]+[d(A[y,'ON',k]['max']) for y in(2026,2027)] for k in(1000,5000,10000,20000)])
v=js('vehicle',6000,18000,5000,0,0);t=js('estimate',2026,'ON',50000,0,0)['total']-js('estimate',2026,'ON',50000,v['claim'],0)['total']
G['vehicle-expenses/index.html','answer']='<p>Say you drove 18,000 km in the year, 6,000 of them for work, and spent $5,000 on fuel, insurance and repairs. You claim a third of the costs, or about %s. If your profit before that claim is $50,000 and you live in Ontario, it saves about %s of income tax and CPP for 2026.</p>'%(d(v['claim']),d(t))
# CRA mileage rate page. Years before 2026 are as printed at canada.ca/automotor-allowances.
G['cra-mileage-rate/index.html','rates']=table(['Where you drive','2027','2026'],[[w+t]+[c(A[y,p,1000][h]) for y in(2027,2026)] for w,p in(('Provinces, ','ON'),('Territories, ','YT')) for t,h in(('first 5,000 km','hi'),('after that','lo'))])
O=[(2025,72),(2024,70),(2023,68),(2022,61),(2021,59),(2020,59),(2019,58),(2018,55),(2017,54),(2016,54),(2015,55)]
G['cra-mileage-rate/index.html','history']=table(['Provinces','First 5,000 km','After that'],[[str(y),c(A[y,'ON',1000]['hi']),c(A[y,'ON',1000]['lo'])] for y in(2027,2026)]+[[str(y),'%d¢'%n,'%d¢'%(n-6)] for y,n in O])
assert [round(js('allowance',2025,p,1000)[h]*100) for p in('ON','YT') for h in('hi','lo')]==[72,66,76,70] # the calculator's 2025 choice
t=js('allowance',2027,'ON',5300)['max']-js('allowance',2027,'ON',4800)['max'];e=js('allowance',2027,'ON',500)['max']
G['cra-mileage-rate/index.html','answer']='<p>You drive 500 km for work in Ontario in 2027. If it is your first claim of the year, the CRA rate pays %s.</p>\n<p>If you had already claimed 4,800 km that year, 200 km count at 77¢ and the other 300 km at 71¢, for %s.</p>'%(d(e),d(t))
# Home office
h=js('homeOffice',120,1000,24,365,22300,40000,0);t=js('estimate',2026,'ON',40000,0,0)['total']-js('estimate',2026,'ON',40000,h['claim'],0)['total']
G['home-office/index.html','answer']='<p>Say you rent a 1,000 sq ft home and use a 120 sq ft room only for work. Your workspace is %s of the home. If rent, heat, power, insurance and maintenance come to $22,300 for the year, you can claim about %s. With a net income of $40,000 before the claim and no other income, that saves about %s of income tax and CPP in Ontario for 2026.</p>'%(pc(h['share']),d(h['claim']),d(t))
W=[('Used only for work, $40,000 net income',24,365,40000),('Used only for work, $1,500 net income',24,365,1500),('Used only for work, a loss for the year',24,365,-2000),('Shared, 8 hours a day for 260 days, $40,000 net income',8,260,40000)]
G['home-office/index.html','table']=table(['The same room and costs','Claim now','Next year'],[[n]+[d(x[k]) for k in('claim','next')] for n,a,b,i in W for x in [js('homeOffice',120,1000,a,b,22300,i,0)]])
# Reseller profit. The same numbers as the calculator's sample, one item on eBay.ca
e=js('resale','ebay',dict(price=45,postIn=12,cost=12,postOut=14,other=1,buyerTax=13,feeTax=13));be=js('priceFor','ebay',dict(price=45,postIn=12,cost=12,postOut=14,other=1,buyerTax=13,feeTax=13),0)
c2=lambda n:'${:,.2f}'.format(n)
G['reseller-profit/index.html','answer']='<p>Say you and your buyer are both in Ontario. You buy a jacket at a thrift store for $12 and sell it on eBay.ca for $45. The buyer also pays you $12 for postage, so %s comes in. eBay takes %s, plus %s of HST on its fees. You spend $14 on postage and $1 on packing.</p>\n<p>After the $12 you paid for the jacket, you keep %s. To break even, you could sell it for as little as %s, with the same $12 postage.</p>'%(c2(e['sale']),c2(e['fee']),c2(e['feeTax']),c2(e['profit']),c2(be))
def most(pl,price):
    o=js('resale',pl,dict(price=price,postIn=12,cost=0,postOut=14,other=1,buyerTax=13,feeTax=13));return c2(o['profit']-20) if o['profit']>=20 else 'Skip it'
G['reseller-profit/index.html','most']=table(['It sells for','eBay.ca','Poshmark','Local pickup'],[[d(n)]+[most(pl,n) for pl in('ebay','poshmark','local')] for n in(20,30,45,60,80,100)])
# A year of reselling. The same numbers as the calculator's sample
net=12000-(600+4000-900)-(1600+1500+400);o=js('estimate',2026,'ON',net,0,50000);it=r(o['fed']+o['prov'])
G['reselling-tax/index.html','answer']='<p>Say you live in Ontario, have a $50,000 job, and sold $12,000 of finds in 2026. What you sold cost you $3,700, and fees, postage and other costs came to $3,500. Your profit is %s, and it adds about %s: %s of income tax and %s of CPP. That is %s of the profit.</p>'%(d(net),d(it+r(o['cpp'])),d(it),d(o['cpp']),pc((it+r(o['cpp']))/net))
G['reselling-tax/index.html','table']=table(['2026 profit']+[d(n) for n in(1000,5000,10000)],[[n]+[d(js('estimate',2026,p,x,0,50000)['total']) for x in(1000,5000,10000)] for n,p in PR])
# Uber and delivery drivers. The same numbers as the calculator's sample
car=r(js('vehicle',30000,38000,11000,0,0)['claim']);net=44500-10500-car-400;o=js('estimate',2026,'ON',net,0,0);it=r(o['fed']+o['prov']);h=r(js('quick','ON',False,42000,0)['collected'])
G['driver-tax/index.html','answer']='<p>Say you drive in Ontario, with $42,000 of fares and $2,500 of tips in 2026. Say the app keeps $10,500. Your car costs $11,000 for the year, and 79%% of your driving is for work, so %s counts. With $400 of other costs, your profit is %s. Set aside about %s: %s of income tax and %s of CPP.</p>\n<p>You also collected %s of HST on the fares. After the $2,100 you paid on your own costs, you send the CRA %s.</p>'%(d(car),d(net),d(it+r(o['cpp'])),d(it),d(o['cpp']),d(h),d(h-2100))
G['driver-tax/index.html','table']=table(['2026 profit']+[d(n) for n in(10000,20000,30000)]+['$10,000 and a job'],[[n]+[d(js('estimate',2026,p,x,0,j)['total']) for x,j in((10000,0),(20000,0),(30000,0),(10000,50000))] for n,p in PR])
# Tax instalments. The same numbers as the calculator's sample, then the lowest profit where net tax owing passes $3,000, to the nearest $100
A,B=[js('estimate',y,'ON',n,0,0) for y,n in((2026,65000),(2027,50000))];tax=lambda o:r(o['fed']+o['prov'])
i=js('instalments',tax(A),r(A['cpp']),tax(B),r(B['cpp']),False,0);assert i['need']
G['tax-instalments/index.html','answer']='<p>Say you live in Ontario, and the business is your only income. Your profit was $65,000 for 2026 and you expect $50,000 for 2027. Your net tax owing is about %s for 2026 and %s for 2027. Both are over $3,000, so you may have to pay instalments.</p>\n<p>With CPP, the 2026 total is about %s, or %s on each date. The 2027 total is about %s, or %s on each date.</p>'%tuple(map(d,(tax(A),tax(B),4*i['prior'],i['prior'],4*i['current'],i['current'])))
def over(p,job):
    s="const c=require('./calc.js'),[p,j]=JSON.parse(process.argv[1]);let n=0,o;do{n++;o=c.estimate(2027,p,n,0,j)}while(o.fed+o.prov<=3000);console.log(n)"
    return round(int(subprocess.run(['node','-e',s,json.dumps([p,job])],capture_output=True,text=True,check=True).stdout),-2)
G['tax-instalments/index.html','table']=table(['Where you live','2027 profit'],[[n,d(over(p,0))] for n,p in PR])
G['tax-instalments/index.html','side']='<p>With a job as well, it takes much less. In Ontario, on top of a $60,000 job, it is about %s of profit.</p>'%d(over('ON',60000))
bad=0
for (f,k),want in G.items():
    text=open(f,encoding='utf-8').read();a,b='<!-- calc:%s -->\n'%k,'\n<!-- /calc -->'
    m=re.search(re.escape(a)+'(.*?)'+re.escape(b),text,re.S)
    if not m: bad+=1;print('MISSING',f,k);continue
    if m[1]!=want:
        if '--write' in sys.argv: open(f,'w',encoding='utf-8').write(text[:m.start(1)]+want+text[m.end(1):]);print('wrote',f,k)
        else: bad+=1;print('OUT OF DATE',f,k)
print(len(G),'worked answers, wrong:',bad);sys.exit(bool(bad))
