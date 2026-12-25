# Independent check: CRA's constant method (R*A - K - credits), with K values as printed in T4127.
import json,subprocess,random
K={2026:dict(F=[0,3804,10241,15685,26024],AB=[0,1224,4309,6160,8628,12331],BC=None,MB=[0,917,5567],NB=[0,2407,4501,11286],NL=[0,2591,3753,6943,11410,14263,17117,22823],NS=[0,1909,2976,3784,9283],NT=[0,1431,5247,8436],NU=[0,1674,3906,8442],ON=[0,2210,4376,5876,8076],PE=[0,1347,3407,4497,6464,8464],SK=[0,1091,4207],YT=[0,1522,3745,7193,18193]),
2027:dict(F=[0,3903,10508,16092,26701],AB=[0,1248,4395,6283,8801,12577],BC=[0,1058,3878,5948,9332,13331,23156],MB=[0,917,5567],NB=[0,2470,4618,11579],NL=[0,2677,3877,7173,11787,14734,17681,23576],NS=[0,1976,3080,3917,9608],NT=[0,1468,5384,8655],NU=[0,1718,4008,8662],ON=[0,2256,4468,5968,8168],PE=[0,1347,3407,4497,6464,8464],SK=[0,1119,4316],YT=[0,1561,3843,7380,18380])}
K[2026]['BC']=K[2027]['BC'] # same brackets and rates both years
js="const c=require('./calc.js');console.log(JSON.stringify([c.years,JSON.parse(require('fs').readFileSync(0)).map(x=>c.total(...x))]))"
random.seed(3);cases=[]
for y in K:
  for p in K[y]:
    if p=='F':continue
    for n in [0,2000,3500,15000,27000,42000,60000,76000,86000,120000,190000,230000,300000,700000,1300000]+[random.randint(0,400000) for _ in range(10)]:
      for j in (0,random.choice([1000,20000,50000,80000,95000])): cases.append([y,p,n,j])
Y,res=json.loads(subprocess.run(['node','-e',js],input=json.dumps(cases),capture_output=True,text=True,check=True).stdout)
def step(a,t,r,k):
    i=max(i for i in range(len(t)) if a>=t[i]); return r[i]*a-k[i]
worst=0;bad=0
for (y,p,n,j),o in zip(cases,res):
    T=Y[str(y)];P=T['p'][p];base={2026:.0495,2027:.0475}[y];M={2026:74600,2027:76700}[y];M2={2026:85000,2027:87400}[y]
    tot1=max(0,min(n+j,M)-3500);emp1=max(0,min(j,M)-3500);tot2=max(0,min(n+j,M2)-M);emp2=max(0,min(j,M2)-M)
    cpp=(tot1-emp1)*(2*base+.02)+(tot2-emp2)*.08
    ded=(tot1-emp1)*(base+.02)+(tot2-emp2)*.08+emp1*.01+emp2*.04
    a=max(0,n+j-ded); ei=min(j*T['ei']['rate'],T['ei']['max']); cr=tot1*base+ei
    hi,lo,x,z=T['fed']['bpa'];bpa=hi if a<=x else lo if a>=z else hi-(a-x)*(hi-lo)/(z-x);cea=min(j,T['fed']['cea'])
    fed=max(0,step(a,T['fed']['t'],T['fed']['r'],K[y]['F'])-.14*(bpa+cr+cea))
    b=P['b']
    if p=='YT':b=bpa+cea
    if p=='MB':b=max(0,15780-max(0,a-200000)*15780/200000)
    t4=max(0,step(a,P['t'],P['r'],K[y][p])-P['r'][0]*(b+cr))
    if p=='ON':
        v1,v2=T['on']['v'];v=0 if t4<=v1 else .2*(t4-v1) if t4<=v2 else .2*(t4-v1)+.36*(t4-v2)
        s=max(0,min(t4+v,2*T['on']['s']-(t4+v)));h=0
        for lo_,cap,prev,rt in((20000,300,0,.06),(36000,450,300,.06),(48000,600,450,.25),(72000,750,600,.25),(200000,900,750,.25)):
            if a>lo_:h=min(cap,prev+rt*(a-lo_))
        t4=t4+v-s+h
    if p=='BC':t4-=min(t4,690 if a<=25570 else max(0,690-(a-25570)*.0356))
    d=max(abs(fed-o['fed']),abs(t4-o['prov']),abs(cpp-o['cpp']));worst=max(worst,d)
    if d>1.6:bad+=1;print('DIFF',y,p,n,j,round(fed-o['fed'],2),round(t4-o['prov'],2),round(cpp-o['cpp'],2))
print(len(cases),'cases, over $1.60 apart:',bad,'largest gap $%.2f'%worst)
