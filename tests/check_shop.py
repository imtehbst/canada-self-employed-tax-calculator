# Checks the spreadsheet pages: prices, Payhip links, titles, descriptions, structured data, sitemap, internal links and example numbers.
# The numbers come from the EXAMPLE workbooks. To compare them with the files too: python3 tests/check_shop.py <folder of workbooks>
import glob,html,json,os,re,sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
SITE='https://imtehbst.github.io/canada-self-employed-tax-calculator/'
SHOP={'t2125-self-employed':('jgWbQ','12.99',''),'t776-rental':('LUDdC','14.99','rental-income/'),'gst-hst-tracker':('Z6PAR','7.99','gst-hst-quick-method/'),'mileage-log':('jRHfx','1.00','vehicle-expenses/'),'reseller-tracker':('hQ8gc','9.99','reseller-profit/')}
# Page: workbook, then (tab, cell, value in the workbook, how the page prints it)
T='Tax time';D='Dashboard'
EXAMPLE={
't2125-self-employed':('Self-Employed-Bookkeeping',[(T,'C9',30480,'$30,480.00'),(T,'C17',260,'$260.00'),(T,'C41',3495.87,'$3,495.87'),(T,'C42',26724.13,'$26,724.13'),(T,'C46',2498.4,'$2,498.40'),(T,'C48',24225.73,'$24,225.73'),
 ('GST-HST','F6',3962.4,'$3,962.40'),('GST-HST','F7',356.69,'$356.69'),('GST-HST','F9',3605.71,'$3,605.71'),('Settings','B12',120,'120 of 1,000 square feet'),('Settings','B13',1000,'1,000 square feet'),('Settings','B17',.12,'12% of the home'),('Settings','B20',4220,'4,220 business kilometres'),('Settings','B19',18000,'out of 18,000'),('Settings','B21',.2344,'23.4%'),
 ('Expenses','E5',1650,'Rent of $1,650'),('Expenses','I5',198,'$198.00'),('Expenses','E9',79.1,'Fuel of $79.10'),('Expenses','H9',2.13,'$2.13'),('Expenses','I9',16.41,'$16.41'),('Expenses','E12',45.2,'$45.20'),('Expenses','F12',5.2,'$5.20'),('Expenses','H12',2.6,'$2.60'),('Expenses','I12',21.3,'$21.30')]),
't776-rental':('Rental-Property-Tracker',[(D,'B5',35890,'$35,890'),(T,'C10',37890,'$37,890'),(T,'C25',16605,'$16,605'),(T,'C27',21285,'$21,285'),(T,'C34',1150,'$1,150'),(T,'C9',90,'$90 of laundry'),(T,'D10',25200,'$25,200'),(T,'D25',16920,'$16,920'),(T,'D27',8280,'$8,280'),(T,'D30',4140,'$4,140'),(T,'E10',12500,'$12,500'),(T,'E25',7040,'$7,040'),(T,'E26',4188,'$4,188'),(T,'E27',9648,'$9,648'),
 (T,'I7',75500,'$75,500'),(T,'I10',75590,'$75,590'),(T,'I12',60,'$60'),(T,'I13',1320,'$1,320'),(T,'I14',19200,'$19,200'),(T,'I16',250,'$250'),(T,'I18',825,'$825'),(T,'I20',10450,'$10,450'),(T,'I22',2880,'$2,880'),(T,'I24',5580,'$5,580'),(T,'I27',39213,'$39,213'),(T,'I32',35073,'$35,073'),
 ('Rent tracker','D5',1650,'$1,650'),('Rent tracker','D6',1500,'$1,500 a month'),('Rent tracker','O6',0,'missed September'),('Rent tracker','Q6',1000,'$1,000 for November'),('Rent tracker','U6',2000,'$2,000 owing'),('Rent in','F11',625,'$625 damage deposit'),('Settings','C8',.5,'share is 50%'),('Settings','D9',.6,'60% of the house')]),
'gst-hst-tracker':('GST-HST-Tracker',[('Return','B8',11450,'$11,450'),('Return','B9',1336.5,'$1,336.50'),('Return','B10',231.27,'$231.27'),('Return','B12',1105.23,'$1,105.23'),('Compare','B5',5144.3,'$5,144.30'),('Compare','C5',3861.98,'$3,861.98'),('Compare','B6',483.08,'$483.08'),('Compare','C6',188.5,'$188.50'),('Compare','C7',300,'$300.00'),('Compare','B8',4661.22,'$4,661.22'),('Compare','C8',3373.48,'$3,373.48'),('Compare','A10','The Quick Method would cost $1,288 less.','$1,288 less'),
 ('Sales','F8',1900,'$1,900 sale to Alberta'),('Sales','G8',95,'$95.00'),('Purchases','F9',5.2,'$5.20'),('Purchases','H9',2.6,'$2.60'),('Purchases','F7',9.1,'$9.10'),('Purchases','G7',.4,'40% for business'),('Purchases','H7',3.64,'$3.64'),('Purchases','E12',1450,'$1,450 laptop'),('Purchases','I12',188.5,'$188.50')]),
'mileage-log':('Mileage-Log',[('Summary','B5',4297,'4,297'),('Summary','C5',1045,'1,045'),('Summary','E5',5342,'5,342 km'),('Summary','B6',18750,'18,750'),('Summary','C6',8300,'8,300'),('Summary','B7',.2292,'22.9%'),('Summary','C7',.1259,'12.6%'),('Summary','B8',1710,'$1,710.00'),('Summary','C8',408.4,'$408.40'),('Summary','B9',1480,'$1,480.00'),('Summary','C9',1620,'$1,620.00'),('Summary','B10',389.6,'$389.60'),('Summary','C10',512.25,'$512.25'),('Summary','B11',120,'$120.00'),('Summary','B12',736.8,'$736.80'),('Summary','B15',22,'$22.00'),('Summary','B16',1038.7,'$1,038.70'),('Summary','C16',319.88,'$319.88'),('Summary','E16',1358.58,'$1,358.58'),('Summary','I17',4092.82,'$4,092.82'),
 ('Settings','G9',.73,'73¢'),('Settings','G10',.67,'67¢'),('Settings','H9',.77,'77¢'),('Settings','H10',.71,'71¢'),('Settings','B13',11.66,'$11.66 a day')]),
'reseller-tracker':('Reseller-Tracker',[('Inventory','F10',10,'$10.00'),('Inventory','I10',44,'$44.00'),('Inventory','J10',12,'$12.00'),('Inventory','K10',14.5,'$14.50'),('Inventory','M10',7.68,'$7.68'),('Inventory','N10',23.82,'$23.82'),('Inventory','O10',.4254,'42.5%'),('Inventory','P10',13,'after 13 days'),('Settings','E5',.13,'13% plus $0.40'),('Settings','F5',.4,'$0.40'),('Settings','B6',90,'90 days'),
 (D,'B20',20,'20 items on eBay'),(D,'F20',27.53,'$27.53'),(D,'B23',7,'The 7 sold on Kijiji'),(D,'F23',44.29,'$44.29'),(D,'B32',12,'12 unsold items'),(D,'B33',199,'cost $199'),(D,'B34',7,'Seven of them'),(D,'B35',92,'$92'),
 (T,'C6',2745,'$2,745.00'),(T,'C10',43,'$43.00'),(T,'C11',769,'$769.00'),(T,'C12',199,'$199.00'),(T,'C13',613,'$613.00'),(T,'C14',2132,'$2,132.00'),(T,'C16',38.2,'$38.20'),(T,'C18',27.9,'$27.90'),(T,'C19',106.05,'$106.05'),(T,'C21',45,'$45.00'),(T,'C22',290,'$290.00'),(T,'C23',119.55,'$119.55'),(T,'C25',322.09,'$322.09'),(T,'C27',1183.21,'$1,183.21')]),
}
bad=0
def check(ok,*why):
    global bad
    if not ok:bad+=1;print('WRONG',*why)
def text(x):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style).*?</\1>','',x[x.find('<body'):]))))
PAGES={os.path.relpath(f,'.').replace(os.sep,'/')[:-len('index.html')]:open(f,encoding='utf-8').read() for f in glob.glob('**/index.html',recursive=True) if not f.startswith('demos')}
titles={}
for p,x in PAGES.items():
    t=html.unescape(re.search('<title>(.*?)</title>',x)[1]);d=html.unescape(re.search('<meta name="description" content="(.*?)"',x)[1])
    check(t not in titles.values(),p,'title used twice');titles[p]=t
    if p.startswith('spreadsheets/'):check(len(t)<60,p,'title is',len(t));check(70<len(d)<160,p,'description is',len(d))
    check(f'<link rel="canonical" href="{SITE}{p}">' in x,p,'canonical');check(f'content="{SITE}{p}"' in x,p,'og:url')
    check(x.count('<h1')==1,p,'h1 count')
    nav=re.search('<nav.*?</nav>',x)[0];check(len(re.findall(r'<a [^>]*>Spreadsheets</a>',nav))==1,p,'nav link')
    ids=set(re.findall(r'\bid="([^"]+)"',x))
    for u in re.findall(r'<(?:a|img|link|script)\b[^>]*?\b(?:href|src)="([^"]+)"',x)+[u[len(SITE):] and '/'+u[len(SITE):] for u in re.findall(r'"('+re.escape(SITE)+r'[^"]*)"',x)]:
        if re.match(r'(https?:|data:|mailto:)',u) or not u:continue
        u,_,frag=u.partition('#');u=u.split('?')[0]
        q=u[1:] if u.startswith('/') else os.path.normpath(os.path.join(p or '.',u or '.'))
        check(os.path.isfile(q) or os.path.isfile(os.path.join(q,'index.html')),p,'broken link',u)
        if frag and not u:check(frag in ids,p,'missing anchor',frag)
    for i in re.findall('<img[^>]*>',x):check(all(a in i for a in(' alt="',' width="',' height="')) and 'alt=""' not in i,p,i)
    for j in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>',x):json.loads(j)
SM=re.findall('<loc>(.*?)</loc>',open('sitemap.xml').read())
check(sorted(SM)==sorted(SITE+p for p in PAGES),'sitemap',set(SM)^{SITE+p for p in PAGES})
hub=PAGES['spreadsheets/']
check('something missing' not in hub and 'nothing is left out' not in hub,'hub: not everything that could be missing is flagged')
for s,(pid,price,calc) in SHOP.items():
    p=f'spreadsheets/{s}/';x=PAGES[p];url='https://payhip.com/b/'+pid
    ld={j['@type']:j for j in map(json.loads,re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>',x))}
    o=ld['Product']['offers'];check((o['price'],o['priceCurrency'],o['url'],o['availability'])==(price,'CAD',url,'https://schema.org/InStock'),p,o)
    check([i['item'] for i in ld['BreadcrumbList']['itemListElement']]==[SITE,SITE+'spreadsheets/',SITE+p],p,'breadcrumb')
    check(set(re.findall(r'payhip\.com/b/(\w+)',x))=={pid},p,'Payhip link');check(x.count(f'href="{url}">Buy on Payhip, ${price}</a>')==2,p,'buy buttons')
    check(f'<p class="price">${price} ' in x and f'${price}.">' in x,p,'price')
    row=re.search(rf'<tr><th scope="row"><a href="{s}/">.*?</tr>',hub);check(row and f'<td>${price}</td>' in row[0],'hub price',s);check(url in hub,'hub link',s)
    c=PAGES[calc];check(re.search(rf'class="btn" href="{url}">[^<]*\${re.escape(price)}</a>',c) and f'spreadsheets/{s}/">What\'s in it</a>' in c,calc or 'index','shop section')
    for w in('not tax advice','help of AI (Claude)','2026','Quebec','CCA') if s!='gst-hst-tracker' else('not tax advice','help of AI (Claude)','2026','Quebec'):check(w in text(x),p,'should say',w)
    body=text(x)
    check('refund' not in x.lower() and 'ReturnPolicy' not in x,p,'no refund promise (owner, Dec 28, 2026)');check(o['shippingDetails']['shippingRate']['value']==0,p,'delivery details')
    for tab,cell,v,shown in EXAMPLE[s][1]:check(shown in body,p,tab,cell,'should show',shown)
# A spreadsheet link inside an answer, or on the due dates page, has the right price straight after it.
PRICE={k:v[1] for k,v in SHOP.items()}|{v[0]:v[1] for v in SHOP.values()};WANT={'':1,'rental-income/':1,'gst-hst-quick-method/':1,'gst-hst-registration/':2,'vehicle-expenses/':1,'cra-mileage-rate/':1,'home-office/':1,'reseller-profit/':1,'tax-deadlines-2027/':2,'tax-instalments/':1}
LINK=r'href="(?:https://payhip\.com/b/|(?:\.\./)?spreadsheets/)([\w-]+)/?">[^<]*</a>(.{0,9})'
for p,n in WANT.items():
    x=PAGES[p];part=re.search(r'(?s)<section class="out".*?</section>',x)[0] if 'class="out"' in x else x[x.find('<main'):x.find('</main>')]
    got=re.findall(LINK,part);check(len(got)==n,p,'answer links',got)
    for k,after in got:check(after.startswith(f' (${PRICE[k]})'),p,'price after link',k,after)
x=PAGES['gst-hst-registration/'];a=x.find('id="yes"');check(-1<a<x.find('/how-register/')<x.find('tracker</a> ($')<x.find('id="no"')<x.find('($12.99)'),'registration: CRA link, then tracker, then T2125')
q='spreadsheets/t2125-self-employed/example.pdf';b=open(q,'rb').read();check(b[:5]==b'%PDF-' and len(b)<500000 and not re.search(rb'/Author|/tmp/|/root|/home',b),q)
for q in glob.glob('spreadsheets/**/*.jpg',recursive=True):check(os.path.getsize(q)<120000,q,'is too big')
if len(sys.argv)>1:
    import openpyxl
    for s,(f,cells) in EXAMPLE.items():
        w=openpyxl.load_workbook(os.path.join(sys.argv[1],f'Canadian-{f}-EXAMPLE.xlsx'),data_only=True)
        for tab,cell,v,shown in cells:
            got=w[tab][cell].value or 0;check(got==v if isinstance(v,str) else abs(got-v)<.005,f,tab,cell,got,'not',v)
print(len(PAGES),'pages,',sum(len(e[1]) for e in EXAMPLE.values()),'example numbers, wrong:',bad);sys.exit(bool(bad))
