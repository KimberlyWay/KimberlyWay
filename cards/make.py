import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import kit
from PIL import Image
ROOT=os.path.dirname(D); OUT=f'{ROOT}/out/assets'; os.makedirs(OUT,exist_ok=True)
SYM={f[:-4]:' '.join(re.findall(r' d="([^"]+)"',open(f'{D}/sym/{f}',encoding='utf-8').read())) for f in os.listdir(f'{D}/sym')}
def sym(s,n,x,y,z,fill): s.add(f'<path transform="translate({x:.1f} {y+z:.1f}) scale({z/960:.5f})" fill="{fill}" d="{SYM[n]}"/>')
b=io.BytesIO(); Image.open(f'{D}/avatar.png').convert('RGB').crop((37,10,1217,1190)).resize((560,560),Image.LANCZOS).save(b,'JPEG',quality=86,subsampling=0); AV=base64.b64encode(b.getvalue()).decode()
SPEC='cbvr'
def save(n,f,m=False):
    for d in (True,False): s=f(theme(d)); open(f'{OUT}/{n}-{"dark" if d else "light"}.svg','w',encoding='utf-8').write(s.done())
    if m:  # for phones: one column; both themes in one file, as <picture> takes one condition reliably
        a,b=f(theme(True),True),f(theme(False),True); assert a.g==b.g; a.out=['<g class="D">',*a.out,'</g><g class="L">',*b.out,'</g>']
        a.css.append('.D{display:none}@media(prefers-color-scheme:dark){.D{display:inline}.L{display:none}}'); open(f'{OUT}/{n}-phone.svg','w',encoding='utf-8').write(a.done())
def chip(s,x,y,t,ic,bg,fg,h=40,z=17,w=600,run=None):
    iw=0 if not ic else 28; W=16+iw+width(t,'Onest',w,z)+17; s.rect(x,y,W,h,h/2,bg)
    if run: s.add(f'<rect class="sh" style="animation-delay:{run[1]:.2f}s" x="{x+1:.1f}" y="{y+1:.1f}" width="{W-2:.1f}" height="{h-2}" rx="{h/2-1}" fill="none" stroke="{run[0]}" stroke-width="2"/>')
    if ic: (s.icon if ic in ICON else lambda *a:sym(s,*a))(ic,x+15,y+h/2-10,20,fg)
    s.text(x+16+iw,y+h/2+z*.35,t,w=w,size=z,fill=fg); return W
def flow(s,x,y,mw,items,bg,fg,gap=8,h=40,run=None):
    cx=x
    if s and run: s.style('.sh{opacity:0;animation:sh 10s ease-in-out infinite}@keyframes sh{0%,14%,100%{opacity:0}5%{opacity:.9}}')
    for i,(t,ic) in enumerate(items):
        W=16+(28 if ic else 0)+width(t,'Onest',600,17)+17
        if cx>x and cx+W>x+mw+.5: cx=x; y+=h+gap
        if s: chip(s,cx,y,t,ic,bg,fg,h,run=run and (run[0],run[1]+i*.16))
        cx+=W+gap
    return y+h
def fan(s,T,cx,cy,R,a0,a1,op=1,flash=False):
    if flash: s.style('.fl{opacity:0;animation:fl 5s ease-out infinite}@keyframes fl{0%,72%,100%{opacity:0}80%{opacity:.5}}')
    st=(a1-a0)/4
    for i,k in enumerate(SPEC):
        p,q=math.radians(a0+st*i),math.radians(a0+st*(i+1)+.4)
        s.add(f'<path d="M{cx} {cy}L{cx+R*math.cos(p):.1f} {cy+R*math.sin(p):.1f}L{cx+R*math.cos(q):.1f} {cy+R*math.sin(q):.1f}Z" fill="{T[k]["acc"]}" opacity="{op}"/>'+(f'<path class="fl" style="animation-delay:{i*.12:.2f}s" d="M{cx} {cy}L{cx+R*math.cos(p):.1f} {cy+R*math.sin(p):.1f}L{cx+R*math.cos(q):.1f} {cy+R*math.sin(q):.1f}Z" fill="#fff"/>' if flash else ''))
def snow(s,W,H,fill,n=16):
    import random; q=random.Random(5); s.style('.sn{animation:sn linear infinite}@keyframes sn{from{transform:translate(0,-20px)}50%%{transform:translate(14px,%dpx)}to{transform:translate(0,%dpx)}}'%(H/2,H+20))
    for i in range(n): d=q.uniform(11,22); s.add(f'<circle class="sn" style="animation-duration:{d:.1f}s;animation-delay:-{q.uniform(0,d):.1f}s" cx="{q.uniform(10,W-20):.0f}" cy="0" r="{q.choice((1.8,2.4,3.2))}" fill="{fill}" opacity="{q.uniform(.35,.8):.2f}"/>')
def button(s,x,y,t,ic,bg,fg,h=46,dl=0):
    """A real button with words on it, a light slides over it now and then."""
    W=20+30+width(t,'Onest',600,17.5)+22; s.defs.append(f'<clipPath id="bt"><rect x="{x}" y="{y}" width="{W:.1f}" height="{h}" rx="{h/2}"/></clipPath>'); s.rect(x,y,W,h,h/2,bg)
    s.style('.bs{animation:bs 7s ease-in-out infinite}@keyframes bs{0%%,55%%{transform:translateX(-90px)}80%%,100%%{transform:translateX(%dpx)}}'%(W+60)); s.add(f'<g clip-path="url(#bt)"><path class="bs" style="animation-delay:{dl:.2f}s" d="M{x+18} {y}h34l-18 {h}h-34Z" fill="#fff" opacity=".35"/></g>')
    (s.icon if ic in ICON else lambda *a:sym(s,*a))(ic,x+19,y+h/2-11,22,fg); s.text(x+50,y+h/2+6.2,t,w=600,size=17.5,fill=fg)
def glints(s,pts,fill):
    s.css.append('.gl{animation:tw 4.5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes tw{0%,100%{transform:scale(.35);opacity:.25}50%{transform:scale(1);opacity:1}}')
    for i,(x,y,r) in enumerate(pts): s.add(f'<path class="gl" style="animation-delay:-{i*1.3:.1f}s" d="{glint(x,y,r)}" fill="{fill}"/>')
def hero(T,m=False):
    W,H=(480,560) if m else (900,392); cx,cy=(240,172) if m else (672,196); L=(0,300,cx) if m else (0,268,cx)
    s=Svg(W,H,'Kimberly. Держу серверы и свой VPN, собираю Android из исходников')
    s.defs.append(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="44"/></clipPath><clipPath id="lens"><circle cx="{cx}" cy="{cy}" r="136"/></clipPath><image id="av" x="{cx-138}" y="{cy-138}" width="276" height="276" href="data:image/jpeg;base64,{AV}"/>')
    s.css.append('.spin{animation:sp 90s linear infinite;transform-origin:%dpx %dpx}@keyframes sp{to{transform:rotate(360deg)}}.ray{stroke-dasharray:80 900;stroke-dashoffset:80;animation:ray 5s cubic-bezier(.5,0,.6,1) infinite}@keyframes ray{from{stroke-dashoffset:80}to{stroke-dashoffset:-560}}'%(cx,cy))
    s.add('<g clip-path="url(#card)">'); s.rect(0,0,W,H,0,T['card']); y0,y1=L[1],cy+(40 if m else 36)
    fan(s,T,cx,cy,620,*((-66,36) if m else (-58,58)))
    snow(s,W,H,'#fff' if T['dark'] else T['v']['acc'])
    s.add(f'<path d="M0 {y0-1.5}L{cx} {y1-4}V{y1+4}L0 {y0+1.5}Z" fill="{T["soft"]}" opacity=".6"/><path class="ray" d="M0 {y0}L{cx} {y1}" stroke="{T["text"]}" stroke-width="6" fill="none"/>')
    s.add(f'<path class="spin" d="{cookie(cx,cy,176,12,.05)}" fill="{T["v"]["chip"]}"/>')
    s.add(f'<use href="#av" clip-path="url(#lens)"/><circle cx="{cx}" cy="{cy}" r="138" fill="none" stroke="{T["card"]}" stroke-width="7"/>')
    glints(s,[(cx+106,cy-104,24),(cx-106,cy+108,17),(cx+128,cy+90,13)],'#fff' if T['dark'] else T['v']['acc']); s.add('</g>')
    if m:
        s.text(240,436,'Kimberly','Unbounded',700,70,T['text'],'middle')
        for i,l in enumerate(('Держу серверы и свой VPN,','собираю Android из исходников')): s.text(240,484+i*34,l,size=25,w=500,fill=T['soft'],anchor='middle')
        return s
    s.text(54,134,'Kimberly','Unbounded',700,75,T['text'])
    for i,l in enumerate(('Держу серверы и свой VPN,','собираю Android из исходников')): s.text(58,182+i*33,l,size=24,w=500,fill=T['soft'])
    x=56
    for t,i in (('WISP VPN','bolt'),('PixelOS 17.2','android'),('Ping','pulse')): x+=chip(s,x,302,t,i,T['card2'],T['text'],46,18)+9
    return s
AREA=[('c','Сети и VPN','route',9,'У каждой страны два пути, прямой и запасной. Если прямой пропал, соединение само уходит на запасной.',
  [('Xray',None),('VLESS Reality',None),('XHTTP',None),('Mihomo',None),('Remnawave',None),('WireGuard',None),('sysctl и BBR',None),('DNS и IPv6',None),('Маршрутизация',None),('CDN',None)]),
 ('b','Linux и серверы','dns',4,'Панель, бот, сайт и ноды живут в Docker. Вход только по ключам, копии по расписанию уходят в облако.',
  [('Ubuntu','ubuntu'),('Arch','archlinux'),('WSL','terminal'),('Docker','docker'),('Caddy','caddy'),('Nginx','nginx'),('Cloudflare','cloudflare'),('Bash','gnubash'),('UFW и Fail2ban','shield'),('Uptime Kuma','uptimekuma')]),
 ('v','Android и ядро','android',6,'Собираю PixelOS для своего POCO F3 и добавляю то, чего не хватало: любимые цвета, камеру, обновления по воздуху.',
  [('AOSP','android'),('PixelOS','phone'),('Ядро Linux','linux'),('KernelSU','key'),('OTA-дельты','swap'),('QEMU','qemu'),('Monet','palette')]),
 ('r','Код и железо','code',5,'Код пишет Claude. С меня идеи, проверка на живом железе и правки, пока не станет как надо.',
  [('Rust','rust'),('Kotlin','kotlin'),('Python','python'),('C#','build'),('JavaScript','javascript'),('Svelte','svelte'),('Tauri','tauri'),('USB HID','usb'),('GitHub Actions','githubactions')])]
def panel(s,T,x,y,w,a,h=None):
    k,t,ic,n,p,items=a; C=T[k]
    L=wrap(p,'Onest',500,18.5,w-56); top=y+104; e=flow(None,0,top+len(L)*27+12,w-52,items,0,0)+28-y
    if s is None: return e
    s.rect(x,y,w,h or e,36,C['box']); s.style(TURN); s.add(f'<path class="tn" d="{cookie(x+56,y+54,29,n,.09 if n>4 else .12,.3)}" fill="{C["acc"]}"/>'); sym(s,ic,x+42,y+40,28,C['on'])
    s.text(x+99,y+62,t,'Unbounded',600,22,C['title']); s.para(x+28,top+14,p,w-56,27,size=18.5,fill=C['body']); flow(s,x+26,top+len(L)*27+12+((h or e)-e),w-52,items,C['chip'],C['chipt'],run=(C['acc'],SPEC.index(k)*2.5))
def stack(T,m=False):
    w=480 if m else 442; c=1 if m else 2; rows=[AREA[i:i+c] for i in range(0,4,c)]; hs=[max(panel(None,T,0,0,w,a) for a in r) for r in rows]
    s=Svg(480 if m else 900,round(64+sum(hs)+16*(len(hs)-1)),'Технический стек и навыки'); s.text(8,38,'Технический стек и навыки','Unbounded',600,27,T['text']); y=64
    for r,h in zip(rows,hs):
        for i,a in enumerate(r): panel(s,T,i*(w+16),y,w,a,h)
        y+=h+16
    return s
def facts(s,x,y,items,C):
    for n,t in items:
        W=max(width(n,'Unbounded',600,25),width(t,'Onest',500,16)); s.text(x,y,n,'Unbounded',600,25,C['acc']); s.text(x,y+25,t,size=16,fill=C['body']); x+=W+34
def pcard(k,label,title,desc,fs,art,btn):
    def f(T,m=False):
        C=T[k]; W,A,x,mw=(480,216,32,416) if m else (900,0,40,470); n=len(wrap(desc,'Onest',500,19,mw)); H=A+180+n*28+62; s=Svg(W,H,label)
        s.defs.append(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="40"/></clipPath>'); s.add('<g clip-path="url(#card)">'); s.rect(0,0,W,H,0,C['box'])
        s.add('<g transform="translate(-476 18)">' if m else '<g transform="translate(-8 6) translate(716 118) scale(1.2) translate(-716 -118)">' if art is art_pixel else '<g transform="translate(-12 31)">'); art(s,T,C); s.add('</g>')
        if m: s.rect(0,A,W,H,0,C['box'])
        s.add('</g>'); s.text(x,A+66,title,'Unbounded',600,30,C['title']); s.para(x,A+102,desc,mw,28,size=19,fill=C['body']); facts(s,x,H-118,fs,C); button(s,x-1,H-72,*btn,C['acc'],C['on']); return s
    return f
def art_wisp(s,T,C):
    A,B=(590,118),(842,118); up='M590 118C650 20 782 20 842 118'; dn='M590 118C650 216 782 216 842 118'
    s.css.append('.w1,.w2{offset-distance:50%%}.w2{opacity:0}.w1{offset-path:path("%s");animation:a1 9s ease-in-out infinite}.w2{offset-path:path("%s");animation:a2 9s ease-in-out infinite}@keyframes a1{0%%,3%%{offset-distance:17%%;opacity:0}10%%{opacity:1}34%%{opacity:1}42%%,100%%{offset-distance:83%%;opacity:0}}@keyframes a2{0%%,50%%{offset-distance:17%%;opacity:0}57%%{opacity:1}84%%{opacity:1}92%%,100%%{offset-distance:83%%;opacity:0}}.dn{stroke-dasharray:2 15}'%(up,dn))
    s.add(f'<path d="{up}" fill="none" stroke="{C["acc"]}" stroke-width="7" stroke-linecap="round"/><path class="dn" d="{dn}" fill="none" stroke="{C["acc"]}" stroke-width="7" stroke-linecap="round" opacity=".7"/>')
    for (x,y),n,i in ((A,6,'pc'),(B,9,'globe')): s.style(TURN); s.add(f'<path class="tn" d="{cookie(x,y,41,n,.08)}" fill="{C["chip"]}"/>'); sym(s,i,x-17,y-17,34,C['chipt'])
    for c in ('w1','w2'): s.add(f'<g class="{c}"><circle r="19" fill="{T["text"]}" opacity=".18"/><path d="{glint(0,0,17,.3)}" fill="{T["text"]}"/></g>')
def art_pixel(s,T,C):
    s.style(TURN); s.style('.tg{animation:tg 8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes tg{0%,24%,100%{transform:none}10%{transform:scale(.86)}}'); s.add(f'<path class="tn" d="{cookie(742,150,132,8,.09,.2)}" fill="{C["chip"]}"/>'); s.rect(672,34,140,260,28,T['v']['on'] if T['dark'] else C['title']); s.rect(680,42,124,250,21,C['acc'])
    s.text(742,122,'17.2','Unbounded',700,38,C['on'],'middle'); s.text(742,148,'alioth',size=17,w=600,fill=C['on'],anchor='middle')
    for i,k in enumerate(SPEC): s.rect(688+(i%2)*56,170+(i//2)*42,52,34,13,T[k]['chip'],f' class="tg" style="animation-delay:{i*1.7:.1f}s"')
def art_ping(s,T,C):
    import random; r=random.Random(7); hs=[34,30,41,36,30,58,38,33,30,44,96,40,34,30,37,32,50,35]
    s.css.append('.b{transform-box:fill-box;transform-origin:bottom;animation:gr 6s ease-in-out infinite}@keyframes gr{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.62)}}')
    for i,h in enumerate(hs): h*=1.35; s.add(f'<rect class="b" style="animation-delay:-{(i*37%60)/10}s" x="{578+i*15.6:.1f}" y="{190-h:.1f}" width="10" height="{h:.1f}" rx="5" fill="{C["acc"] if hs[i]<90 else T["c"]["acc"]}"/>')
PRO=[('wisp','c','WISP: VPN-сервис','WISP','VPN-сервис на основе Remnawave: ноды, бот, личный кабинет и сайт.',[('11','стран'),('до 9','устройств на ключ'),('2','пути на страну')],art_wisp,('Открыть сайт','globe')),
 ('pixelos','v','PixelOS для POCO F3','PixelOS для POCO F3','Личная сборка на основе PixelOS. Обновления весят мегабайты, а не гигабайты.',[('№ 27','сборка'),('34','правки в коде'),('16','репозиториев')],art_pixel,('Смотреть на GitHub','github')),
 ('batteryhub','r','Ping для BatteryHub','Ping для BatteryHub','Дополнение к программе от ferloom: пинг серверов прямо на панели задач Windows.',[('3.1','с этой версии официальное'),('23','языка')],art_ping,('Смотреть на GitHub','github'))]
def heading(t): 
    def f(T): s=Svg(round(width(t,'Unbounded',600,25.5))+16,48,t); s.text(8,33,t,'Unbounded',600,25.5,T['text']); return s
    return f
def pill(t,ic,k='v',i=0):
    def f(T):
        C=T[k]; W=22+30+width(t,'Onest',600,18)+24; s=Svg(round(W)+8,58,t); s.defs.append(f'<clipPath id="bt"><rect y="4" width="{round(W)}" height="50" rx="25"/></clipPath>'); s.rect(0,4,round(W),50,25,C['chip'])
        s.style('.bs{animation:bs 7s ease-in-out infinite}@keyframes bs{0%%,55%%{transform:translateX(-90px)}80%%,100%%{transform:translateX(%dpx)}}'%(W+60)); s.add(f'<g clip-path="url(#bt)"><path class="bs" style="animation-delay:{i*.25:.2f}s" d="M18 4h30l-18 50h-30Z" fill="#fff" opacity=".18"/></g>')
        (s.icon if ic in ICON else lambda *a:sym(s,*a))(ic,20,18,22,C['chipt']); s.text(52,35.5,t,w=600,size=18,fill=C['chipt']); return s
    return f
def half(t,on,right):
    """One half of the language switch; the current language has a tick."""
    def f(T):
        W=round((44 if on else 22)+width(t,'Onest',600,17)+24); s=Svg(W,46,t); C=T['v']; q=f'M{W-1} 1' if not right else 'M1 1'
        d=f'M{W} 1H23A22 22 0 0 0 23 45H{W}' if not right else f'M0 1H{W-23}A22 22 0 0 1 {W-23} 45H0'
        s.add(f'<path d="{d}" fill="{C["chip"] if on else "none"}" stroke="{C["chip"] if T["dark"] else T["line"]}" stroke-width="2"/>')
        if on: sym(s,'check',18,13,20,C['chipt'])
        s.text(44 if on else 22,29,t,w=600,size=17,fill=C['chipt'] if on else T['soft']); return s
    return f
def claude(T,m=False):
    BG,CREAM='#D97757','#F0EEE6'; CARD,INK,SOFT,LAB,TERM=('#30302E','#FAF9F5','#C9C6BC','#E08A6B','#1F1E1D') if T['dark'] else ('#F0EEE6','#1F1E1D','#55534C','#A84B2B','#262624')
    d='Помогает с кодом, серверами и сборками Android. Эту страницу и большинство моих проектов мы сделали вместе.'; W,A,x,mw=(480,212,32,416) if m else (900,0,40,440); n=len(wrap(d,'Onest',500,19.5,mw)); H=A+128+n*28+58 if m else 292
    s=Svg(W,H,'Любимый инструмент: Claude Code'); s.rect(0,0,W,H,40,CARD); y=A+(20 if m else 54)
    s.text(x+1,y,'Любимый инструмент',w=600,size=19,fill=LAB); s.add('<g class="lg">'); s.icon('claude',x,y+13,44,BG); s.add('</g>'); s.style('.lg{animation:st 24s linear infinite;transform-box:fill-box;transform-origin:center}'); s.text(x+56,y+49,'Claude Code','Unbounded',700,38 if m else 40,INK); s.para(x,y+90,d,mw,28,size=19.5,w=500,fill=SOFT); button(s,x-1,H-70,'Узнать больше','terminal',INK,CARD)
    a,b=(32,30) if m else (536,44); w,h=(416,152) if m else (324,204); s.rect(a,b,w,h,24,TERM)
    for i in range(3): s.add(f'<circle cx="{a+24+i*17}" cy="{b+23}" r="5" fill="#55504A"/>')
    s.style('.st{animation:st 7s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes st{to{transform:rotate(360deg)}}.cu{animation:cu 1.1s steps(1) infinite}@keyframes cu{50%{opacity:0}}.ty{animation:ty 11s steps(14) infinite}.wk{animation:wk 11s infinite}.ok{opacity:0;animation:ok 11s infinite}@keyframes wk{0%,24%{opacity:0}27%,66%{opacity:1}68%,100%{opacity:0}}@keyframes ok{0%,68%{opacity:0}71%,96%{opacity:1}100%{opacity:0}}')
    k=b+(68 if m else 88); s.text(a+22,k,'>',n='Mono',w=700,size=18,fill=BG); e=s.text(a+44,k,'сделай красиво',n='Mono',w=500,size=18,fill=CREAM); s.style('@keyframes ty{0%%,3%%{transform:translateX(-%.1fpx)}20%%,100%%{transform:none}}'%e)
    s.defs.append(f'<clipPath id="tm"><rect x="{a}" y="{b}" width="{w-8}" height="{h}"/></clipPath>')
    s.add(f'<g clip-path="url(#tm)"><g class="ty"><rect x="{a+44+e:.1f}" y="{k-20}" width="{e+20:.0f}" height="28" fill="{TERM}"/><rect class="cu" x="{a+50+e:.0f}" y="{k-15}" width="9" height="19" fill="{CREAM}"/></g></g>')
    s.add('<g class="wk"><g class="st">'); s.icon('claude',a+22,k+(25 if m else 31),30,BG); s.add('</g>'); s.text(a+64,k+(47 if m else 53),'Делаю…',n='Mono',w=500,size=18,fill=BG); s.add('</g><g class="ok">'); s.icon('claude',a+22,k+(25 if m else 31),30,BG); s.text(a+64,k+(47 if m else 53),'Готово, принимай',n='Mono',w=500,size=18,fill=CREAM); s.add('</g>'); return s
GEAR=[('Ryzen 5 5600X','chip'),('RTX 3060 Ti','gpu'),('32 ГБ памяти','ram'),('MSI MAG 255XF','monitor'),('Windows 11 и Arch','pc'),('POCO F3','phone'),('Pixel Watch','watch'),('Pixel Buds Pro','earbuds'),('Rainy 75 Pro','keyboard'),('WAIZOWL OGM PRO V2','mouse'),('ESPTIGER Lotus','mousepad'),('Wacom CTL-480','tablet'),('Logitech G PRO X 2 LIGHTSPEED','headset')]
def gear(T,m=False):
    W,A,x,mw=(480,250,26,430) if m else (900,0,38,500); d='Здесь всё собирается, а иногда и ломается.'; n=len(wrap(d,'Onest',500,19,mw)); top=A+102+(n-1)*28+24
    H=round(flow(None,0,top,mw,GEAR,0,0)+34); s=Svg(W,H,'Моё железо'); s.defs.append('<clipPath id="scr"><rect x="0" y="0" width="236" height="138" rx="12"/></clipPath>'); s.rect(0,0,W,H,40,T['card'])
    s.text(x+2,A+66,'Моё железо','Unbounded',600,30,T['text']); s.para(x+2,A+102,d,mw,28,size=19,fill=T['soft']); flow(s,x,top,mw,GEAR,T['card2'],T['text'])
    ox,oy=(112,30) if m else (608,(H-222)/2); s.add(f'<g transform="translate({ox} {oy:.0f})">'); K=T['v']
    s.rect(-10,-10,256,158,20,K['chip']); s.rect(104,146,28,20,0,K['chip']); s.rect(74,162,88,10,5,K['chip'])
    s.add('<g clip-path="url(#scr)">'); s.rect(0,0,236,138,0,K['box']); fan(s,T,60,69,260,-58,58); s.add(f'<path class="spin" d="{cookie(60,69,40,12,.05)}" fill="{K["title"]}"/>'); s.add('</g>')
    s.style('.ky{opacity:0;animation:ky 9s infinite}@keyframes ky{0%,7%,100%{opacity:0}2%,4%{opacity:1}}.wl{animation:wl 4s ease-in-out infinite}@keyframes wl{0%,70%,100%{transform:none}80%{transform:translateY(6px)}}'); s.css.append('.spin{animation:sp 60s linear infinite;transform-origin:60px 69px}@keyframes sp{to{transform:rotate(360deg)}}')
    s.rect(6,186,176,46,12,K['chip'])
    for a in range(3):
        for b in range(10):
            if a<2 or b not in (4,5,6): s.rect(14+b*16.3,193+a*12,12.5,8.5,3,K['box']); s.rect(14+b*16.3,193+a*12,12.5,8.5,3,K['acc'],f' class="ky" style="animation-delay:-{((a*10+b)*53%90)/10}s"')
    s.rect(14+3*16.3+16.3,217,45,8.5,3,K['acc']); s.rect(204,184,34,50,17,K['chip']); s.rect(218.5,193,5,13,2.5,K['acc'],' class="wl"'); s.add('</g>'); return s
def build(lang):
    global OUT; kit.LANG=lang; A='assets/en' if lang=='en' else 'assets'; OUT=f'{ROOT}/out/{A}'; os.makedirs(OUT,exist_ok=True)
    save('lang-ru',half('Русский',lang=='ru',False)); save('lang-en',half('English',lang=='en',True))
    save('hero',hero,True); save('stack',stack,True); save('h-projects',heading('Проекты')); save('h-more',heading('Ещё')); save('claude',claude,True); save('gear',gear,True)
    for n,*a in PRO: save('p-'+n,pcard(*a),True)
    LINKS=[('site','Сайт','globe','c','https://mywisp.uk/'),('shop','Кабинет','cart','c','https://shop.mywisp.uk/'),('bot','Telegram-бот','telegram','c','https://t.me/vpnwispbot'),('status','Статус серверов','pulse','c','https://kuma.mywisp.uk/status/wisp')]
    G='https://github.com/KimberlyWay/'
    MORE=[('sysctl','sysctl для VPN-нод','speed','v',G+'Optimized-sysctl-for-VPN-nodes'),('sysmon','Монитор сервера','pulse','v',G+'sys-monitor'),('rules','Правила Mihomo','route','v',G+'mihomo-rule-sets'),('status2','Animated Status','code','v',G+'BetterDiscord-Animated-Status'),('tones','ShipTones','music','v','https://github.com/shipkovivan250-cmd/ShipTones')]
    for L in (LINKS,MORE):
        for j,(n,t,i,k,u) in enumerate(L): save('l-'+n,pill(t,i,k,j))
    PH={'hero','stack','claude','gear','activity'}|{'p-'+p[0] for p in PRO}
    LIVE='https://raw.githubusercontent.com/KimberlyWay/KimberlyWay/output/'  # redrawn by .github/workflows/activity.yml
    def pic(n,alt,w='width="100%"'): return pic_(n,alt,w).replace(A+'/activity',LIVE+('en/' if lang=='en' else '')+'activity')
    def pic_(n,alt,w): return '<picture>'+(f'<source media="(max-width: 600px)" srcset="{A}/{n}-phone.svg">' if n in PH else '')+f'<source media="(prefers-color-scheme: dark)" srcset="{A}/{n}-dark.svg"><img src="{A}/{n}-light.svg" {w} alt="{tr(alt)}"></picture>'
    row=lambda L:''.join(f'<a href="{u}">{pic("l-"+n,t,"")}</a>' for n,t,i,k,u in L)
    URL={'wisp':'https://mywisp.uk/','pixelos':G+'pixelos-alioth','batteryhub':G+'BatteryHub-Ping'}
    R=['<p align="right">'+''.join(f'<a href="{u}">{pic("lang-"+n,t,"")}</a>' for n,t,u in (('ru','Русский','https://github.com/KimberlyWay'),('en','English',G+'KimberlyWay/blob/main/README.en.md')))+'</p>',pic('hero','Kimberly. Держу серверы и свой VPN, собираю Android из исходников'),pic('stack','Технический стек и навыки, ниже то же самое текстом'),'@@DETAILS@@','<a href="https://claude.com/claude-code">'+pic('claude','Любимый инструмент: Claude Code. Эту страницу и большинство моих проектов мы сделали вместе')+'</a>',pic('h-projects','Проекты','')]
    for n,k,l,*_ in PRO:
        R.append(f'<a href="{URL[n]}">{pic("p-"+n,l)}</a>')
        if n=='wisp': R.append(row(LINKS))
    R+=[pic('h-more','Ещё',''),row(MORE),pic('gear',tr('Моё железо')+': '+', '.join(tr(g[0]) for g in GEAR)),pic('activity','Мой месяц на GitHub: календарь, где яркость дня показывает число правок'),'@@CREDITS@@']
    E='.en' if lang=='en' else ''
    open(f'{ROOT}/out/README{E}.md','w',encoding='utf-8',newline='\n').write(('\n\n'.join(R)+'\n').replace('@@DETAILS@@',open(f'{D}/details{E}.md',encoding='utf-8').read().strip()).replace('@@CREDITS@@',open(f'{D}/credits{E}.md',encoding='utf-8').read().strip()))
    print({f:os.path.getsize(f'{OUT}/{f}')//1024 for f in sorted(os.listdir(OUT)) if 'dark' in f or 'phone' in f})
for lang in ('ru','en'): build(lang)
