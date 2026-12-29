# The month on GitHub as a calendar: python activity.py <folder>
import sys,os,json,datetime,urllib.request; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import kit
MON='января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
MEN='January February March April May June July August September October November December'.split()
def date(d,short=False):
    if kit.LANG=='en': return f'{MEN[d.month-1][:3 if short else None]} {d.day}'
    return f'{d.day} {MON[d.month-1][:3 if short else None]}'
def month(D):
    """This week and the four before it, from a Monday."""
    b=datetime.date.fromisoformat(D[-1][0]); a=(b-datetime.timedelta(b.weekday()+28)).isoformat(); return [x for x in D if x[0]>=a]
def page(login):
    """The numbers everyone sees on the profile: GitHub's own page, no token needed."""
    r=urllib.request.Request(f'https://github.com/users/{login}/contributions',headers={'User-Agent':'Mozilla/5.0 profile-cards'}); h=urllib.request.urlopen(r,timeout=30).read().decode()
    ids={i:d for c in re.findall(r'<td[^>]*data-date=[^>]*>',h) for d in re.findall(r'data-date="([\d-]+)"',c) for i in re.findall(r' id="([^"]+)"',c)}
    n={i:0 if t=='No' else int(t.replace(',','')) for i,t in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution',h)}
    D=sorted((d,n[i]) for i,d in ids.items() if i in n); assert len(D)>=35,'the page has changed'; return month(D)
def api(login):
    q='query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    r=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':{'l':login}}).encode(),{'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'User-Agent':'profile-cards'}); d=json.load(urllib.request.urlopen(r,timeout=30))
    return month(sorted((x['date'],x['contributionCount']) for w in d['data']['user']['contributionsCollection']['contributionCalendar']['weeks'] for x in w['contributionDays']))
def load(login='KimberlyWay'):
    try: return page(login)
    except Exception as e: print('page:',e,'- asking the API'); return api(login)
def many(n,a,b,c,one,more):
    if kit.LANG=='en': return one if n==1 else more
    return a if n%10==1 and n%100!=11 else b if 2<=n%10<=4 and not 12<=n%100<=14 else c
def activity(T,D,m=False):
    day=lambda i:datetime.date.fromisoformat(D[i][0]); a,b=day(0),day(-1); W=480 if m else 900; g=8; cw=(416-6*g)/7 if m else 58; ch=44 if m else 42; cx,cy=(32,232) if m else (W-40-7*cw-6*g,66)
    H=round(cy+16+5*(ch+g)+58); s=Svg(W,H,'Мой месяц на GitHub'); s.rect(0,0,W,H,40,T['card']); x=32 if m else 40
    s.text(x,68,'Месяц на GitHub','Unbounded',600,30 if m else 27,T['text']); s.text(x,100,f'{date(a)} – {date(b)}',size=19,fill=T['soft'])
    N=sum(n for _,n in D); act=sum(n>0 for _,n in D); best=max(n for _,n in D); fx,fy=x,(152 if m else 172); A=T['v']['acc']
    F=((N,many(N,'вклад','вклада','вкладов','contribution','contributions')),(act,many(act,'день с правками','дня с правками','дней с правками','active day','active days')),(best,'за лучший день')); big=max(width(str(n),'Unbounded',600,32) for n,_ in F)
    for n,t in F:
        if m: q=max(width(str(n),'Unbounded',600,27),width(t,'Onest',500,16)); s.text(fx,fy,str(n),'Unbounded',600,27,A); s.text(fx,fy+25,t,size=16,fill=T['soft']); fx+=q+24
        else: s.text(fx,fy,str(n),'Unbounded',600,32,A); s.text(fx+big+16,fy-2,t,size=19,fill=T['soft']); fy+=54
    L=[T['card2']]+[tone('v',t,46) for t in ((34,48,64,82) if T['dark'] else (84,70,54,36))]; I=[T['soft']]+([T['text']]*2+[tone('v',10,30)]*2 if T['dark'] else [tone('v',14,34)]*2+['#FFFFFF']*2)
    lev=lambda n:0 if n==0 else 1 if n<4 else 2 if n<10 else 3 if n<20 else 4
    s.style('.sw{opacity:0;animation:sw 9s ease-in-out infinite}@keyframes sw{0%,12%,100%{opacity:0}5%{opacity:.7}}.td{animation:td 2.6s ease-in-out infinite}@keyframes td{0%,100%{opacity:1}50%{opacity:.35}}')
    for i,t in enumerate(('Пн','Вт','Ср','Чт','Пт','Сб','Вс')): s.text(cx+i*(cw+g)+cw/2,cy,t,w=600,size=16,fill=T['soft'],anchor='middle')
    for i in range(35):
        r,c=divmod(i,7); X,Y=cx+c*(cw+g),cy+16+r*(ch+g)
        if i>=len(D): s.add(f'<rect x="{X+1:.1f}" y="{Y+1:.1f}" width="{cw-2:.1f}" height="{ch-2}" rx="12" fill="none" stroke="{T["line"]}" stroke-width="1.6" stroke-dasharray="5 5"/>'); continue
        n=D[i][1]; l=lev(n); d=day(i); s.rect(X,Y,cw,ch,13,L[l])
        if l: s.add(f'<rect class="sw" style="animation-delay:{(r+c)*.16:.2f}s" x="{X+1:.1f}" y="{Y+1:.1f}" width="{cw-2:.1f}" height="{ch-2}" rx="12" fill="none" stroke="{T["text"]}" stroke-width="2"/>')
        if i==len(D)-1: s.add(f'<rect class="td" x="{X-3:.1f}" y="{Y-3:.1f}" width="{cw+6:.1f}" height="{ch+6}" rx="16" fill="none" stroke="{A}" stroke-width="2.4"/>')
        s.text(X+cw/2,Y+ch/2+6,date(d,True) if d.day==1 else str(d.day),w=700 if l else 500,size=15.5 if d.day==1 else 17,fill=I[l],anchor='middle')
    y=cy+16+5*(ch+g)+22; e=cx+7*cw+6*g; q=width('Больше','Onest',500,16); s.text(e-q,y,'Больше',size=16,fill=T['soft']); e-=q+10
    for c in reversed(L): s.rect(e-18,y-14,18,18,6,c); e-=23
    s.text(e-5,y,'Меньше',size=16,fill=T['soft'],anchor='end'); return s
def write(out,D):
    for kit.LANG,o in (('ru',out),('en',out+'/en')): cards(o,D)
def cards(out,D):
    os.makedirs(out,exist_ok=True)
    for dark in (True,False): open(f'{out}/activity-{"dark" if dark else "light"}.svg','w',encoding='utf-8').write(activity(theme(dark),D).done())
    a,b=activity(theme(True),D,True),activity(theme(False),D,True); a.out=['<g class="D">',*a.out,'</g><g class="L">',*b.out,'</g>']; a.css.append('.D{display:none}@media(prefers-color-scheme:dark){.D{display:inline}.L{display:none}}'); open(f'{out}/activity-phone.svg','w',encoding='utf-8').write(a.done())
if __name__=='__main__': D=load(); write(sys.argv[1],D); print(D[0][0],'..',D[-1][0],'sum',sum(n for _,n in D),'days',sum(n>0 for _,n in D))
