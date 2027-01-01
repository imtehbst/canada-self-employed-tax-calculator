# Checks the 2027 due dates page: every date in its tables, worked out again from the CRA's rules, with the right weekday.
# Holidays from canada.ca/en/revenue-agency/services/tax/public-holidays.html, outside Quebec, read January 1, 2027.
import datetime,html,os,re,sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
D=datetime.date
HOL={D(2027,1,1),D(2027,3,26),D(2027,3,29),D(2027,5,24),D(2027,7,1),D(2027,8,2),D(2027,9,6),D(2027,9,30),D(2027,10,11),D(2027,11,11),D(2027,12,27),D(2027,12,28)}
def counts(d):
    while d.weekday()>4 or d in HOL:d+=datetime.timedelta(1)
    return d
long=lambda d:f'{d:%B} {d.day}, {d.year}'
def cell(d):return long(d)+f' ({d:%A})'+('' if counts(d)==d else f' On time by {counts(d):%A}, {long(counts(d))}')
x=open('tax-deadlines-2027/index.html',encoding='utf-8').read()
T=[[tuple(re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',c))).strip().replace('( ','(') for c in re.findall(r'(?s)<t[hd][^>]*>(.*?)</t[hd]>',r)) for r in re.findall(r'(?s)<tr>(.*?)</tr>',b)] for b in re.findall(r'(?s)<tbody>(.*?)</tbody>',x)]
quarters=[('October to December 2026',D(2027,1,31)),('January to March 2027',D(2027,4,30)),('April to June 2027',D(2027,7,31)),('July to September 2027',D(2027,10,31)),('October to December 2027',D(2028,1,31))]
main=[(D(2027,4,30),'Pay what you owe for 2026','Pay what you owe for 2026'),(D(2027,6,15),'File your 2026 return','File your 2026 return')]
want=[[(cell(d),a,b) for d,a,b in main],[(cell(D(2027,m,15)),) for m in(3,6,9,12)],[(q,cell(d)) for q,d in quarters]]
bad=0
def check(ok,*why):
    global bad
    if not ok:bad+=1;print('WRONG',*why)
check(len(T)==3,'tables',len(T))
for t,w in zip(T,want):
    check(len(t)==len(w),len(t),'rows, not',len(w))
    for a,b in zip(t,w):check(a==b,a,'not',b)
# Every other full date in the text is one of these, and its weekday is right if it has one.
known={long(d) for d in [d for d,*_ in main]+[D(2027,m,15) for m in(3,6,9,12)]+[d for _,d in quarters]+[counts(d) for _,d in quarters]}|{'January 1, 2027','August 2, 2027','December 31, 2026'}
body=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',x[x.find('<body'):])))
for d in re.findall(r'[A-Z][a-z]+ \d{1,2}, 20\d\d',body):check(d in known,'unknown date',d)
for w,d in re.findall(r'(\w+day), ([A-Z][a-z]+ \d{1,2}, 20\d\d)',body):check(datetime.datetime.strptime(d,'%B %d, %Y').strftime('%A')==w,w,d)
front=open('index.html',encoding='utf-8').read();check('two years running' not in front and 'either of the two years before' in front,'front page instalment wording')
for p in('index.html','gst-hst-quick-method/index.html','gst-hst-registration/index.html'):check('tax-deadlines-2027/">' in open(p,encoding='utf-8').read(),p,'link')
check('<script>' not in x,'the page should need no script')
print(sum(map(len,want)),'table rows, wrong:',bad);sys.exit(bool(bad))
