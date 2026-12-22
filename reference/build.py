"""Jyotish Cosmos - REPORT DESIGN REFERENCE (layout + SVG chart generator).
Values come from the human's real reference chart (tests/fixtures/golden/real_jhora_sreegeethesh.json).
Port this CSS + chart code into backend/report/html_builder.py. Text wording here is a layout sample only."""
import math, datetime

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
ABBR = {s: s[:3] for s in SIGNS}
# South Indian grid: sign index -> (row, col)
GRID = {11:(0,0),0:(0,1),1:(0,2),2:(0,3),3:(1,3),4:(2,3),5:(3,3),6:(3,2),7:(3,1),8:(3,0),9:(2,0),10:(1,0)}
COL = {"Su":"#f5c542","Mo":"#dfe6ff","Ma":"#e0573a","Me":"#8fd16a","Ju":"#f0b34a","Ve":"#f3b7d8","Sa":"#5b6cff","Ra":"#8a8a98","Ke":"#b8b0a0"}
GOLD, INK, INDIGO = "#b8892e", "#1b1f3b", "#2a2f6b"

# name, abbr, sign index, deg, min, nakshatra, pada, nak lord, house, dignity
P = [
 ("Ascendant","Asc",9,8,17,"Uttara Ashadha",4,"Sun",1,"-"),
 ("Sun","Su",3,18,32,"Aslesha",1,"Mercury",7,"Friend"),
 ("Moon","Mo",11,8,33,"Uttara Bhadrapada",2,"Saturn",3,"Friend"),
 ("Mars","Ma",4,2,21,"Magha",1,"Ketu",8,"Friend"),
 ("Mercury","Me",4,13,35,"Purva Phalguni",1,"Venus",8,"Friend"),
 ("Jupiter","Ju",4,25,19,"Purva Phalguni",4,"Venus",8,"Friend"),
 ("Venus","Ve",2,3,34,"Mrigasira",4,"Mars",6,"Friend"),
 ("Saturn","Sa",2,26,20,"Punarvasu",2,"Jupiter",6,"Friend"),
 ("Rahu","Ra",0,12,19,"Aswini",4,"Ketu",4,"-"),
 ("Ketu","Ke",6,12,19,"Swati",2,"Rahu",10,"-"),
]
LORD = ["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"]
D9 = {"Asc":11,"Su":8,"Mo":5,"Ma":0,"Me":4,"Ju":7,"Ve":7,"Sa":1,"Ra":3,"Ke":9}

def chart(title, sub, place, lagna_sign, size=330):
    c = size/4
    o = [f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    o.append(f'<rect width="{size}" height="{size}" rx="10" fill="#fff"/>')
    for s,(r,cc) in GRID.items():
        x, y = cc*c, r*c
        lag = (s == lagna_sign)
        o.append(f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{"#fbf3df" if lag else "#fff"}" stroke="{INK}" stroke-width="1.2"/>')
        o.append(f'<text x="{x+(27 if lag else 6)}" y="{y+13}" font-size="8.5" fill="#8a8aa0" letter-spacing=".6">{ABBR[SIGNS[s]].upper()}</text>')
        if lag:
            o.append(f'<line x1="{x}" y1="{y}" x2="{x+22}" y2="{y+22}" stroke="{GOLD}" stroke-width="2"/>')
        for i,(txt,k) in enumerate(place.get(s, [])):
            fill = GOLD if k == "Asc" else INK
            o.append(f'<circle cx="{x+10}" cy="{y+27+i*14.5-3}" r="3.2" fill="{COL.get(k,GOLD)}" stroke="{INK}" stroke-width=".4"/>')
            o.append(f'<text x="{x+18}" y="{y+27+i*14.5}" font-size="10.5" font-weight="600" fill="{fill}">{txt}</text>')
    o.append(f'<rect x="{c+1.5}" y="{c+1.5}" width="{2*c-3}" height="{2*c-3}" fill="#f4f2ea" stroke="{INK}" stroke-width="1.2"/>')
    o.append(f'<text x="{size/2}" y="{size/2-8}" text-anchor="middle" font-size="15" font-weight="700" fill="{INDIGO}">{title}</text>')
    o.append(f'<text x="{size/2}" y="{size/2+10}" text-anchor="middle" font-size="9.5" fill="#6a6a80">{sub}</text>')
    o.append('</svg>')
    return "".join(o)

d1 = {}
for n,a,s,d,m,*_ in P:
    d1.setdefault(s, []).append((f"{a} {d}°{m:02d}′", a))
d9 = {}
for a,s in D9.items():
    d9.setdefault(s, []).append((a, a))

def lon(s,d,m): return s*30 + d + m/60
LAG = lon(9,8,17)
def wheel():
    cx = cy = 150; R = 118
    o = ['<svg viewBox="-22 -22 344 344" xmlns="http://www.w3.org/2000/svg" class="wheel">']
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R+22}" fill="none" stroke="#b8892e" stroke-opacity=".45"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#fff" stroke-opacity=".25"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R-38}" fill="none" stroke="#fff" stroke-opacity=".12"/>')
    for i in range(12):
        t = math.radians(180 + (i*30 - (LAG % 30)))
        o.append(f'<line x1="{cx+(R-38)*math.cos(t):.1f}" y1="{cy-(R-38)*math.sin(t):.1f}" x2="{cx+(R+22)*math.cos(t):.1f}" y2="{cy-(R+22)*math.sin(t):.1f}" stroke="#fff" stroke-opacity=".2"/>')
    for n,a,s,d,m,*_ in P[1:]:
        t = math.radians(180 + ((lon(s,d,m) - LAG) % 360))
        x, y = cx + R*math.cos(t), cy - R*math.sin(t)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{COL[a]}" fill-opacity=".25"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{COL[a]}"/>')
        tx, ty = cx + (R+34)*math.cos(t), cy - (R+34)*math.sin(t)
        o.append(f'<text x="{tx:.1f}" y="{ty+3:.1f}" text-anchor="middle" font-size="9" fill="#cfd4ff">{a}</text>')
    o.append(f'<path d="M{cx-R-30},{cy} l10,-6 v12 z" fill="#b8892e"/><text x="{cx-R-28}" y="{cy-12}" font-size="9" fill="#e6c36a">ASC</text>')
    o.append('</svg>')
    return "".join(o)

def rows():
    r = []
    for n,a,s,d,m,nk,pd,nl,h,dg in P:
        r.append(f'<tr><td><span class="dot" style="background:{COL.get(a,GOLD)}"></span><b>{n}</b></td><td>{d}°{m:02d}′</td><td>{SIGNS[s]}</td><td>{LORD[s]}</td>'
                 f'<td class="c">{h}</td><td>{nk}</td><td class="c">{pd}</td><td>{nl}</td><td>{dg}</td></tr>')
    return "".join(r)

jd = (datetime.datetime(2004,8,4,12,25) - datetime.datetime(2000,1,1,12,0)).total_seconds()/86400 + 2451545.0

def tl():
    y0, y1, W = 2016, 2066, 640
    X = lambda y: (y - y0)/(y1 - y0)*W
    segs = [("Mercury",2016.1,2033.1,"#2e9e6b"),("Ketu",2033.1,2040.1,"#e0a030"),("Venus",2040.1,2060.1,"#2e9e6b"),("Sun",2060.1,2066,"#d2504a")]
    o = [f'<svg viewBox="0 0 {W} 92" class="tl" xmlns="http://www.w3.org/2000/svg">']
    for nme,a,b,cl in segs:
        o.append(f'<rect x="{X(a):.1f}" y="30" width="{X(b)-X(a)-3:.1f}" height="30" rx="6" fill="{cl}" fill-opacity=".9"/>')
        o.append(f'<text x="{(X(a)+X(b))/2-1:.1f}" y="49" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">{nme}</text>')
        o.append(f'<text x="{X(a):.1f}" y="78" font-size="9" fill="#6a6a80">{int(a)}</text>')
    nx = X(2026.97)
    o.append(f'<line x1="{nx:.1f}" y1="14" x2="{nx:.1f}" y2="66" stroke="{INK}" stroke-width="2"/><circle cx="{nx:.1f}" cy="12" r="4" fill="{INK}"/>')
    o.append(f'<text x="{nx+7:.1f}" y="16" font-size="10" font-weight="700" fill="{INK}">You are here · Dec 2026</text></svg>')
    return "".join(o)

CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Inter,'DejaVu Sans',sans-serif;color:#1b1f3b;font-size:10pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:210mm;height:297mm;padding:17mm 16mm 14mm;position:relative;overflow:hidden;page-break-after:always;background:#fbfaf6}
.foot{position:absolute;left:16mm;right:16mm;bottom:8mm;display:flex;justify-content:space-between;font-size:7.5pt;color:#8a8aa0;border-top:1px solid #e4e0d4;padding-top:2.5mm}
.sec{display:flex;align-items:center;gap:10px;margin:0 0 4mm}.sec .n{width:30px;height:30px;border-radius:50%;background:#2a2f6b;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center}
.sec h2{margin:0;font-size:19pt;letter-spacing:-.3px}.sec small{display:block;font-size:8.5pt;color:#8a8aa0;font-weight:500;letter-spacing:.4px;text-transform:uppercase}
.lead{font-size:10.5pt;color:#464a6e;margin:0 0 5mm}
.cover{background:radial-gradient(circle at 78% 70%,#2c2f8f 0,#12163f 45%,#080b24 100%);color:#fff;padding:22mm 18mm}
.cover:before{content:"";position:absolute;inset:0;background-image:radial-gradient(#fff 0.6px,transparent 0.8px),radial-gradient(#cfd4ff 0.5px,transparent 0.7px);background-size:46px 46px,71px 71px;background-position:0 0,23px 31px;opacity:.35}
.cover>*{position:relative}.eyebrow{letter-spacing:3px;font-size:8.5pt;color:#e6c36a;text-transform:uppercase}
.cover h1{font-size:38pt;line-height:1.05;margin:6mm 0 3mm;letter-spacing:-1px}.cover .name{font-size:17pt;color:#e6c36a;font-weight:600}
.cover .meta{color:#b9bff0;font-size:10pt;margin-top:2mm}.wheel{position:absolute;left:50%;margin-left:-64mm;top:86mm;width:128mm;opacity:.97}
.anch{position:absolute;left:18mm;right:18mm;bottom:20mm;display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.card{border:1px solid rgba(230,195,106,.55);background:rgba(255,255,255,.06);border-radius:12px;padding:4mm}.card small{color:#e6c36a;letter-spacing:1.5px;font-size:7pt;text-transform:uppercase}
.card b{display:block;font-size:15pt;margin:1mm 0}.card span{font-size:8.5pt;color:#b9bff0}
.kv{display:grid;grid-template-columns:1fr 1fr;gap:2.5mm 6mm;margin-bottom:6mm}.kv div{background:#fff;border:1px solid #e4e0d4;border-radius:10px;padding:2.5mm 4mm}
.kv small{display:block;font-size:7pt;letter-spacing:1px;text-transform:uppercase;color:#8a8aa0}.kv b{font-size:10.5pt}
.terms{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}.term{background:#fff;border:1px solid #e4e0d4;border-top:3px solid #b8892e;border-radius:10px;padding:4mm}
.term h4{margin:0 0 1.5mm;font-size:10.5pt}.term p{margin:0;font-size:8.8pt;color:#464a6e}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:6mm}.chart{width:100%;border-radius:10px;box-shadow:0 1px 0 #e4e0d4,0 8px 22px rgba(27,31,59,.08)}
.cap{font-size:8.5pt;color:#6a6a80;margin:2mm 0 0;text-align:center}.note{background:#fff;border-left:4px solid #b8892e;border-radius:6px;padding:3.5mm 5mm;margin-top:6mm;color:#464a6e;font-size:9.5pt}
table{width:100%;border-collapse:collapse;font-size:8.4pt;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 1px 0 #e4e0d4}
th{background:#2a2f6b;color:#fff;text-align:left;font-weight:600;padding:2.6mm 2mm;font-size:7.8pt;letter-spacing:.3px}td{padding:2.7mm 2mm;border-bottom:1px solid #eeeadd}tr:nth-child(even) td{background:#faf8f1}.c{text-align:center}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;border:1px solid #1b1f3b55}
.find{background:#fff;border:1px solid #e4e0d4;border-radius:14px;overflow:hidden;box-shadow:0 8px 22px rgba(27,31,59,.07)}
.find header{background:linear-gradient(90deg,#2a2f6b,#4b3f9b);color:#fff;padding:4mm 6mm}.find header b{font-size:13pt}.find header span{display:block;font-size:8.5pt;color:#d9dcff}
.row{display:grid;grid-template-columns:24mm 1fr;gap:4mm;padding:2.4mm 6mm;border-top:1px solid #eeeadd}.row i{font-style:normal;font-size:7.5pt;letter-spacing:1.2px;color:#b8892e;font-weight:700;padding-top:1mm}.row p{margin:0;font-size:9.3pt}
.leg{display:flex;gap:6mm;font-size:8.5pt;color:#464a6e;margin:2mm 0 0}.leg span:before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px;background:var(--c)}
.tl{width:100%;margin-top:2mm}.h3{font-size:12pt;margin:5mm 0 1mm}.ad{margin-top:2mm}.ad td:first-child{font-weight:600}.ad td:nth-child(-n+3){white-space:nowrap}
"""

def page(n, body, label):
    return f'<section class="page">{body}<div class="foot"><span>Jyotish Cosmos · {label}</span><span>{n}</span></div></section>'

cover = f"""<section class="page cover">{wheel()}
<div class="eyebrow">Vedic · South Indian · Astro-Psychology</div>
<h1>Birth Chart<br>Report</h1><div class="name">Sreegeethesh</div>
<div class="meta">4 August 2004 · 5:55 PM · Thiruthani, Tamil Nadu, India<br>Sidereal zodiac · Lahiri ayanamsa · Whole-sign houses</div>
<div class="anch"><div class="card"><small>Lagna · Body &amp; path</small><b>Capricorn</b><span>8°17′ · Uttara Ashadha, pada 4</span></div>
<div class="card"><small>Rasi · Mind &amp; emotions</small><b>Pisces</b><span>8°33′ · Uttara Bhadrapada, pada 2</span></div>
<div class="card"><small>Sun · Core self</small><b>Cancer</b><span>18°32′ · Aslesha, pada 1</span></div></div></section>"""

p2 = f"""<div class="sec"><div class="n">1</div><h2>Your details<small>The facts your chart is built from</small></h2></div>
<p class="lead">Everything in this report is calculated from the moment and place you were born. Change any one of them and the chart changes.</p>
<div class="kv"><div><small>Name</small><b>Sreegeethesh</b></div><div><small>Gender</small><b>Male</b></div>
<div><small>Date of birth</small><b>4 August 2004 (Wednesday)</b></div><div><small>Time of birth</small><b>5:55 PM</b></div>
<div><small>Place</small><b>Thiruthani, Tamil Nadu</b></div><div><small>Coordinates</small><b>13.176° N, 79.616° E</b></div>
<div><small>Time zone used</small><b>UTC +05:30</b></div><div><small>Ayanamsa</small><b>Lahiri (Chitrapaksha)</b></div>
<div><small>Julian Day (UT)</small><b>{jd:.4f}</b></div><div><small>House system</small><b>Whole sign</b></div></div>
<div class="h3" style="margin-top:2mm">Three words you will meet on every page</div>
<div class="terms"><div class="term"><h4>Lagna</h4><p>The sign rising on the eastern horizon at your birth. Think of it as your body, your temperament and the way the world first meets you.</p></div>
<div class="term"><h4>Rasi</h4><p>The sign your Moon was in. It describes your mind: how you feel, react and recover. Most Indian horoscope talk starts here.</p></div>
<div class="term"><h4>Nakshatra</h4><p>One of 27 star-groups the Moon travels through, each 13°20′ wide. Your Moon&#39;s nakshatra sets the rhythm of your life periods (dashas).</p></div></div>"""

p3 = f"""<div class="sec"><div class="n">2</div><h2>Your charts<small>Rasi (D1) and Navamsa (D9)</small></h2></div>
<p class="lead">The South Indian chart keeps the signs fixed in their boxes. Aries is always the second box on top, and signs run clockwise. The gold corner marks your Lagna.</p>
<div class="charts"><div>{chart("Rasi · D1","Sreegeethesh","", 9) if False else chart("Rasi · D1","4 Aug 2004 · 17:55", d1, 9)}<p class="cap">Planets with degree in sign</p></div>
<div>{chart("Navamsa · D9","the soul&#39;s promise", d9, 11)}<p class="cap">Signs only: the finer, inner layer of each planet</p></div></div>
<div class="note"><b>At a glance.</b> Your Lagna is Capricorn (8°17′). Your Moon is in Pisces, your 3rd house. Your Sun is in Cancer, your 7th house. Leo, your 8th house, holds three planets: Mars, Mercury and Jupiter. Gemini, your 6th house, holds Venus and Saturn.</div>
<div class="h3" style="margin-top:7mm">How to read the chart</div>
<div class="terms"><div class="term"><h4>Find the gold corner</h4><p>That box is house 1, your Lagna. Count clockwise from it: the next box is house 2, then 3, and so on.</p></div>
<div class="term"><h4>Read the short names</h4><p>Su Sun · Mo Moon · Ma Mars · Me Mercury · Ju Jupiter · Ve Venus · Sa Saturn · Ra Rahu · Ke Ketu · Asc Ascendant.</p></div>
<div class="term"><h4>Two layers</h4><p>D1 shows the outer life you can see. D9, the Navamsa, shows the inner strength of each planet and is read for promise and maturity.</p></div></div>"""

p4 = f"""<div class="sec"><div class="n">4</div><h2>Planet positions<small>Where every planet stood at your birth</small></h2></div>
<p class="lead">Read each row left to right: where the planet is, who rules that sign, which house of your life it occupies, and which star-group (nakshatra) and star-lord it sits with.</p>
<table><tr><th>Planet</th><th>Degree</th><th>Rasi</th><th>Rasi lord</th><th class="c">House</th><th>Nakshatra</th><th class="c">Pada</th><th>Nak. lord</th><th>Dignity</th></tr>{rows()}</table>
<div class="leg"><span style="--c:#f5c542">Sun</span><span style="--c:#dfe6ff">Moon</span><span style="--c:#e0573a">Mars</span><span style="--c:#8fd16a">Mercury</span><span style="--c:#f0b34a">Jupiter</span><span style="--c:#f3b7d8">Venus</span><span style="--c:#5b6cff">Saturn</span></div>
<div class="note">Dignity here is the natural friendship between the planet and the lord of the sign it sits in. Rahu and Ketu are shadow points and carry no dignity. Houses are counted whole-sign from your Lagna (Capricorn = house 1).</div>"""

p5 = f"""<div class="sec"><div class="n">6</div><h2>One finding, explained<small>The pattern every planet and house will follow</small></h2></div>
<div class="find"><header><b>Saturn · Atmakaraka</b><span>Gemini 26°20′ · Punarvasu pada 2 · 6th house</span></header>
<div class="row"><i>FACT</i><p>Saturn rules your Lagna (Capricorn) and your 2nd house (Aquarius), yet sits in your 6th. It holds the highest degree of any planet in its sign, which makes it your Atmakaraka, the planet of the soul&#39;s main lesson.</p></div>
<div class="row"><i>SEEN BY</i><p>Venus shares the sign (22° apart). Ketu looks at it from Libra by the 9th aspect, if you use the optional Rahu–Ketu aspect rule.</p></div>
<div class="row"><i>IT SEES</i><p>From 26°20′ Gemini, Saturn looks at Leo (3rd), Sagittarius (7th) and Pisces (10th), so it watches your Moon at 8°33′ and the planets in Leo.</p></div>
<div class="row"><i>MEANING</i><p>A pull toward patience, duty and earned confidence. In the 6th house this shows as steady effort and routine. The shadow side, because Saturn watches the Moon, is worry and over-thinking.</p></div>
<div class="row"><i>TIMING</i><p>Strongest in the Mercury–Saturn period, June 2030 to February 2033.</p></div>
<div class="row"><i>PRACTICE</i><p><b>Behaviour:</b> keep one small daily routine for 40 days. <b>Traditional (optional):</b> helping workers or elders on Saturdays.</p></div></div>
<div class="h3">Your life timeline</div>{tl()}
<div class="leg"><span style="--c:#2e9e6b">Push</span><span style="--c:#e0a030">Steady</span><span style="--c:#d2504a">Slow down</span></div>
<table class="ad"><tr><th>Now</th><th>From</th><th>To</th><th>Why it matters</th></tr>
<tr><td>Mercury · Rahu</td><td>Aug 2025</td><td>Mar 2028</td><td>Mercury sits in Leo (8th house) with Mars and Jupiter. Rahu sits in Aries (4th house).</td></tr>
<tr><td>Mercury · Jupiter</td><td>Mar 2028</td><td>Jun 2030</td><td>Jupiter, in Leo at 25°19′, is Mercury&#39;s companion in the 8th house.</td></tr>
<tr><td>Mercury · Saturn</td><td>Jun 2030</td><td>Feb 2033</td><td>Saturn, the Atmakaraka, is activated (see the finding above).</td></tr></table>
<div class="note" style="margin-top:3mm;padding:2.5mm 5mm;font-size:8.5pt"><b>Layout sample.</b> Wording and timeline colours here only show the design. Real colours come from the timing model.</div>"""

html = f"<!doctype html><html><head><meta charset='utf-8'><title>Jyotish Cosmos · Report design reference</title><style>{CSS}</style></head><body>" + cover + \
    page(2,p2,"Report design reference") + page(3,p3,"Report design reference") + page(4,p4,"Report design reference") + page(5,p5,"Report design reference") + "</body></html>"
open("reference_report.html","w",encoding="utf-8").write(html)
print("html bytes", len(html))
