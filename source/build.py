"""Builds the Biscayne themes from palettes, scenes and one shared body."""
import os, sys, math, urllib.parse
OUT = sys.argv[1]

# ---------- colour helpers ----------
def rgb(h): h=h.lstrip('#'); return [int(h[i:i+2],16)/255 for i in (0,2,4)]
def hx(c): return '#'+''.join(f'{round(max(0,min(1,x))*255):02x}' for x in c)
lin=lambda x: x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
gam=lambda x: 12.92*x if x<=.0031308 else 1.055*max(x,0)**(1/2.4)-.055
def lab(h):
    r,g,b=map(lin,rgb(h))
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3); m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3); s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    return [.2104542553*l+.793617785*m-.0040720468*s, 1.9779984951*l-2.428592205*m+.4505937099*s, .0259040371*l+.7827717662*m-.808675766*s]
def unlab(v):
    L,a,b=v; l=(L+.3963377774*a+.2158037573*b)**3; m=(L-.1055613458*a-.0638541728*b)**3; s=(L-.0894841775*a-1.291485548*b)**3
    return hx([gam(4.0767416621*l-3.3077115913*m+.2309699292*s),gam(-1.2684380046*l+2.6097574011*m-.3413193965*s),gam(-.0041960863*l-.7034186147*m+1.707614701*s)])
def mix(a,b,t): A,B=lab(a),lab(b); return unlab([x+(y-x)*t for x,y in zip(A,B)])
def rgba(h,a): return 'rgba(%d, %d, %d, %.2f)'%(*[round(x*255) for x in rgb(h)],a)

# ---------- palettes ----------
NEON=dict(red='#ff6070',pink='#ff7edb',purple='#c792ff',violet='#a78bff',indigo='#8c9bff',blue='#4db5ff',sky='#5fd0ff',cyan='#36f9f6',teal='#3fe0c5',green='#72f1b8',leaf='#a5f58c',lime='#d6f76a',yellow='#fede5d',amber='#fede5d',orange='#ff9447',coral='#ff8576')
MIDNIGHT=dict(dark=True,bg='#241b2f',bg2='#2e2341',card='#30244a',raised='#33264d',side='#1f1729',glass='#4a3870',amount=42,ink='#ffffff',ink2='#cbbfe3',mute='#8f86ad',inactive='#aaa1cf',
  line='#c8aaff',primary='#f92aad',soft='#ff7edb',accent='#36f9f6',onaccent='#1b1424',deep='#1b1424',shadow='#0a0416',edge=('#ffffff',.42,'#36f9f6',.30,'#ff7edb',.10),
  glow=[('60vmax 42vmax at 88% -8%','#36f9f6',.20),('70vmax 50vmax at 4% 22%','#8c52ff',.34),('90vmax 48vmax at 62% 112%','#f92aad',.40)],c=NEON,second='#8c52ff')
MNIGHT=dict(dark=True,bg='#0c2136',bg2='#12304a',card='#143450',raised='#173a58',side='#091a2b',glass='#1c4f6c',amount=38,ink='#ffffff',ink2='#b5d6e4',mute='#7699ad',inactive='#93b8cc',
  line='#9be7f5',primary='#ff4f9a',soft='#ff8fc0',accent='#2de2e6',onaccent='#06202b',deep='#0a1b2d',shadow='#020c16',edge=('#ffffff',.44,'#2de2e6',.38,'#ff8fc0',.12),
  glow=[('66vmax 44vmax at 92% -6%','#a06bff',.28),('74vmax 54vmax at 0% 30%','#12c2c9',.34),('92vmax 50vmax at 66% 114%','#ff4f9a',.48)],c=dict(NEON,pink='#ff7fb8',purple='#d3a4ff',amber='#ffd166',yellow='#ffd166',orange='#ff9e5e',coral='#ff8a7a',teal='#2fe0cb',red='#ff7482'),second='#12c2c9')
MDAY=dict(dark=False,bg='#fdeee9',bg2='#f4e4e4',card='#ffffff',raised='#ffffff',side='#fff8f5',glass='#ffffff',amount=52,ink='#17304a',ink2='#48627a',mute='#8093a5',inactive='#647b8f',
  line='#1c4a6b',primary='#d4197c',soft='#b5126a',accent='#007f8c',onaccent='#ffffff',deep='#17304a',shadow='#3a5a7a',edge=('#ffffff',.95,'#ffffff',.65,'#ffffff',.30),
  glow=[('70vmax 48vmax at 94% -6%','#ffb27a',.62),('76vmax 58vmax at -4% 34%','#6fe3e1',.70),('94vmax 54vmax at 64% 114%','#ff8fc0',.62)],
  c=dict(red='#cf2440',pink='#d4197c',purple='#8b3fc9',violet='#6a4bd6',indigo='#4a57cf',blue='#1c72c9',sky='#0f7fb8',cyan='#007f94',teal='#00807a',green='#147d52',leaf='#4b7f1d',lime='#6b7a00',yellow='#a87400',amber='#b06f00',orange='#c25410',coral='#cf4631'),second='#12c2c9')
BLACKOUT=dict(dark=True,bg='#000000',bg2='#0d0d14',card='#12121b',raised='#191924',side='#000000',glass='#34344a',amount=38,ink='#ffffff',ink2='#bcbccd',mute='#80809a',inactive='#8f8faa',
  line='#d9d9ff',primary='#ff3d9e',soft='#ff86c8',accent='#0bd3d3',onaccent='#001a1a',deep='#07070c',shadow='#000000',edge=('#ffffff',.40,'#0bd3d3',.46,'#ff86c8',.12),
  glow=[('46vmax 30vmax at 96% -6%','#0bd3d3',.26),('84vmax 36vmax at 50% 116%','#ff3d9e',.34)],c=dict(NEON,cyan='#25e6e6',pink='#ff86c8'),second='#0bd3d3')

AFTER=dict(MIDNIGHT,bg='#0f0a19',bg2='#181126',card='#1a132a',raised='#221a36',side='#0b0713',glass='#3d3060',deep='#0b0713',shadow='#000000',
  glow=[('70vmax 40vmax at 90% -10%','#8c52ff',.26),('100vmax 40vmax at 40% 116%','#d32a8c',.34)])
TURBO=dict(dark=True,bg='#0b1030',bg2='#141a44',card='#161d4b',raised='#1c2458',side='#080c24',glass='#2d3d8c',amount=40,ink='#ffffff',ink2='#bcc8f2',mute='#8089bd',inactive='#9ba7dc',
  line='#a9c4ff',primary='#2f7bff',soft='#86c5ff',accent='#ff74d4',onaccent='#2a0620',deep='#090e2a',shadow='#02040f',edge=('#ffffff',.42,'#4fd8ff',.34,'#ff74d4',.10),
  glow=[('66vmax 44vmax at 90% -8%','#4b5dff',.30),('92vmax 48vmax at 50% 114%','#d13bd0',.36)],c=dict(NEON,blue='#5aa8ff',violet='#a99bff',indigo='#98a5ff'),second='#d13bd0')
REWIND=dict(dark=True,bg='#13202a',bg2='#1b2c38',card='#1e303d',raised='#253a48',side='#0d1820',glass='#2c4857',amount=40,ink='#fff8ec',ink2='#d3d3c6',mute='#8d9a9d',inactive='#aab5b3',
  line='#f3dfb6',primary='#e8592f',soft='#ffb27c',accent='#ffcf5e',onaccent='#2a1a00',deep='#101b24',shadow='#03080c',edge=('#ffffff',.38,'#ffcf5e',.24,'#ffb27c',.10),
  glow=[('66vmax 44vmax at 90% -8%','#2a9d8f',.28),('90vmax 48vmax at 40% 114%','#e8592f',.32)],c=dict(NEON,pink='#ff8fa0',purple='#cfa6ff',cyan='#5ce0dc',teal='#4fd1b8',red='#ff7a68',yellow='#ffd76a',amber='#ffcf5e',orange='#ff9d4d'),second='#ffcf5e')
SBNIGHT=dict(dark=True,bg='#26131f',bg2='#35192a',card='#421f34',raised='#4c263d',side='#1c0d17',glass='#77395a',amount=40,ink='#ffffff',ink2='#e6c3cf',mute='#a98796',inactive='#c8a3b2',
  line='#ffc9d2',primary='#f0573f',soft='#ff9d8a',accent='#7ce8d2',onaccent='#06251f',deep='#1f0e19',shadow='#10040b',edge=('#ffffff',.42,'#7ce8d2',.26,'#ff9d8a',.12),
  glow=[('66vmax 44vmax at 90% -8%','#2fb7a6',.22),('90vmax 50vmax at 50% 114%','#f0573f',.40)],c=dict(NEON,cyan='#6fe9e4',teal='#7ce8d2',red='#ff7f86'),second='#2fb7a6')
SBDAY=dict(MDAY,bg='#eaf6f0',bg2='#dcebe5',side='#f6fbf8',ink='#2c2740',ink2='#5a5672',mute='#8b87a0',inactive='#716d88',line='#4b3f63',primary='#c93a28',soft='#ad2e1f',accent='#00786c',deep='#2c2740',shadow='#5c4f6e',
  glow=[('70vmax 48vmax at 94% -6%','#ffc6b0',.62),('94vmax 54vmax at 50% 114%','#ffb0a0',.60)],second='#2fb7a6')

PASTEL=dict(red='#ff9aa8',pink='#ffb3dc',purple='#d9b8ff',violet='#c0b4ff',indigo='#aebcff',blue='#9cc9ff',sky='#9fdcff',cyan='#98ecea',teal='#93e6d0',green='#a9ebb8',leaf='#c2eea0',lime='#dcef9a',yellow='#ffe9a3',amber='#ffdc9a',orange='#ffc09a',coral='#ffaa9c')
GELNIGHT=dict(dark=True,bg='#25233a',bg2='#312e49',card='#38355a',raised='#413d66',side='#1e1c30',glass='#565080',amount=40,ink='#f6f1ff',ink2='#cfc8e6',mute='#9a93b8',inactive='#b5add0',
  line='#dcd0ff',primary='#c2619c',soft='#ffbfe2',accent='#a6ecd6',onaccent='#0d2b22',deep='#1d1b2e',shadow='#0b0a16',edge=('#ffffff',.40,'#a6ecd6',.26,'#ffbfe2',.10),
  glow=[('66vmax 44vmax at 90% -8%','#7f8cff',.24),('90vmax 48vmax at 50% 114%','#ff9ccb',.30)],c=PASTEL,second='#8fd8c4')
GELDAY=dict(MDAY,bg='#f6f0fb',bg2='#eae3f2',side='#fbf8fe',ink='#3a3357',ink2='#625b80',mute='#948db0',inactive='#7a7399',line='#5b4d8a',primary='#b0417f',soft='#93336a',accent='#2b7a69',deep='#3a3357',shadow='#6f64a0',
  glow=[('70vmax 48vmax at 94% -6%','#cfe0ff',.70),('94vmax 54vmax at 50% 114%','#ffd0e4',.70)],second='#8fd8c4')
PIERNIGHT=dict(dark=True,bg='#16191d',bg2='#20242a',card='#23282f',raised='#2b3139',side='#111417',glass='#3f4854',amount=40,ink='#f4f6f8',ink2='#c0c7cf',mute='#858e98',inactive='#a2abb5',
  line='#d3dde6',primary='#1f94a3',soft='#7fdbe4',accent='#7fdbe4',onaccent='#04262a',deep='#101316',shadow='#000000',edge=('#ffffff',.34,'#7fdbe4',.18,'#ffffff',.06),
  glow=[('70vmax 44vmax at 88% -10%','#4a6a7a',.26),('90vmax 40vmax at 50% 116%','#2b7f8c',.26)],c=dict(NEON,cyan='#6fdde2',pink='#f59ac4',purple='#c3a5f0',red='#f47f88',green='#86dba8',blue='#74b4ee',orange='#f2a25e'),second='#5d6b78')
PIERDAY=dict(MDAY,bg='#f1f3f4',bg2='#e4e8ea',side='#f8f9fa',ink='#23292f',ink2='#545e68',mute='#8a949d',inactive='#6d7780',line='#3b4852',primary='#0f7f8d',soft='#0b6671',accent='#0f7f8d',deep='#23292f',shadow='#55636f',
  glow=[('70vmax 48vmax at 94% -6%','#cfe3ea',.80),('94vmax 54vmax at 50% 114%','#bfe0e3',.70)],second='#8fa3b0')
LIFTOFF=dict(dark=True,bg='#0c0f1c',bg2='#151a2c',card='#181d31',raised='#20263e',side='#090b15',glass='#39415f',amount=40,ink='#fff9f0',ink2='#d2cfda',mute='#8d8ca3',inactive='#aaa8c0',
  line='#ffe2bd',primary='#d9691e',soft='#ffb978',accent='#c4a8ff',onaccent='#1b0f33',deep='#0a0d18',shadow='#000000',edge=('#ffffff',.38,'#ffb978',.26,'#c4a8ff',.10),
  glow=[('66vmax 44vmax at 88% -10%','#5b63b8',.26),('90vmax 44vmax at 30% 116%','#d9691e',.30)],c=dict(NEON,purple='#c4a8ff',violet='#b3a0ff',pink='#ff9cc0',amber='#ffc870',yellow='#ffdb84',orange='#ff9d52',red='#ff7f78'),second='#c4a8ff')
POOLNIGHT=dict(dark=True,bg='#06283a',bg2='#0b3449',card='#0e3d54',raised='#134961',side='#041d2b',glass='#1d5a78',amount=36,ink='#ffffff',ink2='#bfe0ec',mute='#7ba3b5',inactive='#9cc3d3',
  line='#b4ecff',primary='#0a84e0',soft='#7fd0ff',accent='#ffd27a',onaccent='#2b1a00',deep='#05202e',shadow='#00090f',edge=('#ffffff',.52,'#a6f0ff',.36,'#ffffff',.10),
  glow=[('66vmax 44vmax at 88% -8%','#1fb5d6',.30),('90vmax 48vmax at 40% 114%','#0a84e0',.34)],c=dict(NEON,blue='#6cbcff',violet='#b3a6ff',purple='#cdaeff',red='#ff8890'),second='#1fb5d6')
POOLDAY=dict(MDAY,bg='#e3f6fa',bg2='#d3ebf1',side='#f4fbfd',ink='#0f3044',ink2='#40606f',mute='#7f9aa8',inactive='#5f7c8b',line='#1b5a78',primary='#0071c9',soft='#0061ab',accent='#00788a',deep='#0f3044',shadow='#2b6a88',
  glow=[('70vmax 48vmax at 94% -6%','#ffffff',.70),('94vmax 54vmax at 50% 114%','#7fdcec',.70)],second='#1fb5d6')

def day(bg,bg2,side,ink,ink2,inactive,primary,soft,accent,second,shadow,glow,amount=52,edge=None):
    return soften(dict(MDAY0,edge=edge or MDAY0['edge'],bg=bg,bg2=bg2,side=side,ink=ink,ink2=ink2,mute=mix(inactive,'#ffffff',.22),inactive=inactive,line=mix(ink,primary,.15),primary=primary,soft=soft,accent=accent,deep=ink,shadow=shadow,glow=glow,second=second),amount)
MDAY0=MDAY

# ---------- calmer versions: softer text, colours and glows, fuller glass ----------
def soften(p,amount):
    d=p['dark']; q=dict(p); q['amount']=amount
    g=mix(p['ink2'],p['inactive'],.5) if d else p['ink2']          # what bright colours lean towards
    if d: q['ink']=mix('#ffffff',p['ink2'],.22)
    q['primary']=mix(p['primary'],g,.14 if d else .10); q['soft']=mix(p['soft'],g,.16 if d else .06); q['accent']=mix(p['accent'],g,.20 if d else .04)
    q['c']={k:mix(v,g,.20 if d else .08) for k,v in p['c'].items()}
    q['glow']=[(w,c,a*.62) for w,c,a in p['glow']]
    e=p['edge']; k=.55 if d else .8; q['edge']=(e[0],e[1]*k,e[2],e[3]*k,e[4],e[5]*.8)
    return q
MIDNIGHT=soften(MIDNIGHT,46); MNIGHT=soften(MNIGHT,48); MDAY=soften(MDAY,50); BLACKOUT=soften(BLACKOUT,46)
AFTER=soften(AFTER,46); TURBO=soften(TURBO,48); REWIND=soften(REWIND,60); SBNIGHT=soften(SBNIGHT,50); SBDAY=soften(SBDAY,50)
GELNIGHT=soften(GELNIGHT,50); GELDAY=soften(GELDAY,52); PIERNIGHT=soften(PIERNIGHT,48); PIERDAY=soften(PIERDAY,56); LIFTOFF=soften(LIFTOFF,48); POOLNIGHT=soften(POOLNIGHT,46); POOLDAY=soften(POOLDAY,48)
MIDDAY=day('#f2ecfb','#e6ddf3','#faf7fe','#2f2350','#5d5080','#75699a','#b8178a','#97126f','#0b7885','#8c52ff','#6a4fa8',[('60vmax 42vmax at 88% -8%','#a9ecf2',.75),('70vmax 50vmax at 4% 22%','#cfb8ff',.80),('90vmax 48vmax at 62% 112%','#ffb0dc',.80)])
BLACKDAY=day('#ffffff','#f0f0f4','#ffffff','#17171f','#55555f','#6f6f7c','#d0157a','#ad1064','#007c80','#0bd3d3','#6b6b80',[('46vmax 30vmax at 96% -6%','#b9f1f1',.60),('84vmax 36vmax at 50% 116%','#ffc4e2',.70)],58,('#ffffff',.95,'#ffffff',.65,'#17171f',.14))  # white on white needs a line
AFTERDAY=day('#eeeaf4','#e1dbea','#f8f6fb','#2b2440','#5a5272','#726a8c','#8a2f9a','#702580','#0b7885','#ff9d7a','#5d5080',[('70vmax 40vmax at 90% -10%','#cdbff0',.70),('100vmax 40vmax at 40% 116%','#ffc9b4',.80)])
ARCDAY=day('#fbeef6','#f1e0ec','#fef8fc','#38204f','#664f7e','#7f6a96','#c4177f','#a01168','#0b7885','#8c52ff','#8a5a9a',[('60vmax 42vmax at 88% -8%','#c4f0f2',.70),('90vmax 48vmax at 50% 112%','#ffb8d8',.80)])
TURBODAY=day('#e9effc','#dae3f6','#f6f9ff','#182553','#4a5784','#64719d','#1d5fe0','#164ab4','#a8258a','#d13bd0','#4a5da8',[('66vmax 44vmax at 90% -8%','#c3d4ff',.80),('92vmax 48vmax at 50% 114%','#f2c0f0',.70)])
REWDAY=day('#f7efdf','#ece2ce','#fcf8ee','#23323c','#56625f','#6f7a75','#c0431c','#9c3514','#1f7268','#f2bd4b','#8a7450',[('66vmax 44vmax at 90% -8%','#bfe3da',.70),('90vmax 48vmax at 40% 114%','#ffd0a8',.80)],58)
LIFTDAY=day('#e8f0f8','#d9e4ef','#f6f9fc','#1f2a42','#505c76','#6a7690','#b04e0c','#8f3f08','#6a4bb8','#c4a8ff','#54688a',[('66vmax 44vmax at 88% -10%','#cddcf6',.80),('90vmax 44vmax at 30% 116%','#ffd9b4',.80)],54)
SKY=lambda c,t=.30: mix(c,'#0c2136',t)       # night sky, a step closer to the page colour
DAY=lambda c,t=.30: mix(c,'#fdeee9',t)

# ---------- scenes (drawn as small SVGs) ----------
def uri(s): return 'url("data:image/svg+xml,'+urllib.parse.quote(s,safe="=:/ '(),.-").replace('"',"'")+'")'
def svg(w,h,body,par='xMidYMid meet'): return uri(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' preserveAspectRatio='{par}'>{body}</svg>")
def sun(stops,op,cuts=True,hy=640,r=205):
    g=''.join(f"<stop offset='{o}' stop-color='{c}'/>" for o,c in stops)
    bars=''.join(f"<rect x='0' y='{hy-d}' width='1000' height='{h}'/>" for d,h in [(150,5),(122,8),(93,11),(62,14),(30,17)]) if cuts else ''
    return svg(1000,1000,f"<defs><linearGradient id='s' x1='0' y1='0' x2='0' y2='1'>{g}</linearGradient><mask id='m'><rect width='1000' height='{hy}' fill='#fff'/><g fill='#000'>{bars}</g></mask></defs>"
      f"<circle cx='500' cy='{hy-20}' r='{r}' fill='url(#s)' mask='url(#m)' opacity='{op}'/>")
def grid(line,horizon,op):
    W,H=1600,360; d=''.join(f'M{W/2+i*34:.0f} 0L{W/2+i*250:.0f} {H}' for i in range(-22,23))+''.join(f'M0 {H*(k/13)**2.3:.1f}H{W}' for k in range(1,14))
    return svg(W,H,f"<defs><linearGradient id='f' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='.2'/><stop offset='1' stop-color='#fff'/></linearGradient><mask id='n'><rect width='{W}' height='{H}' fill='url(#f)'/></mask></defs><path d='{d}' stroke='{line}' stroke-width='1.4' fill='none' opacity='{op}' mask='url(#n)'/><path d='M0 1H{W}' stroke='{horizon}' stroke-width='2' opacity='.4'/>",'none')
def water(c1,c2,op):
    # sun glitter: soft lens-shaped glints, tight at the horizon and wider towards the viewer
    import random; R=random.Random(11); b=''
    for k in range(34):
        t=(k+.5)/34; y=5+350*t**1.55; spread=70+150*t
        for _ in range(2 if k%3 else 3):
            w=(34+70*t)*R.uniform(.45,1.25); h=.8+2.6*t; x=800+R.gauss(0,.5)*spread
            b+=f"<path d='M{x-w:.0f} {y:.1f}q{w:.0f} {-h*2:.1f} {2*w:.0f} 0q{-w:.0f} {h*2:.1f} {-2*w:.0f} 0' fill='{R.choice([c1,c2])}' opacity='{op*(1-.55*t)*R.uniform(.5,1):.2f}'/>"
    return svg(1600,360,b,'xMidYMin slice')
def stars(n,op,seed,col='#ffffff',h=600):
    import random; R=random.Random(seed); b=''
    for _ in range(n):
        y=h*R.random()**1.5; b+=f"<circle cx='{R.uniform(0,1600):.0f}' cy='{y:.0f}' r='{R.choice([.7,.8,1,1.4])}' opacity='{op*(1-y/h)*R.uniform(.4,1):.2f}'/>"
    return svg(1600,h,f"<g fill='{col}'>{b}</g>",'xMidYMin slice')
def skyline(col,op,light,lop):
    # low art deco hotels on the far shore, stepped towers with a few lit windows
    import random; R=random.Random(5); d='';w=''
    x=0
    while x<1600:
        bw=R.choice([26,34,44,58]); far=abs(x-800)/800; bh=(12+58*far**1.3)*R.uniform(.55,1.15); y=100-bh
        d+=f'M{x} 100V{y:.0f}h{bw}V100z'
        if bh>34: s=bw*.28; d+=f'M{x+s:.0f} {y:.0f}v-7h{bw-2*s:.0f}v7zM{x+bw/2-1.2:.1f} {y-7:.0f}v-11h2.4v11z'
        for yy in range(int(y)+7,94,9):
            for xx in range(int(x)+5,int(x+bw)-4,8):
                if R.random()<.22: w+=f'M{xx} {yy}h2.6v3h-2.6z'
        x+=bw+R.choice([0,0,4,16])
    return svg(1600,100,f"<path d='{d}' fill='{col}' opacity='{op}'/><path d='{w}' fill='{light}' opacity='{lop}'/>",'none')
def arc(k=1,mid='#ffffff',haze='.26'):
    # the lit edge of a planet: a hairline that runs from aqua to pink
    return svg(1600,300,"<defs><linearGradient id='a'><stop offset='0' stop-color='#0bd3d3' stop-opacity='0'/><stop offset='.28' stop-color='#0bd3d3'/><stop offset='.5' stop-color='"+mid+"'/><stop offset='.72' stop-color='#ff3d9e'/><stop offset='1' stop-color='#ff3d9e' stop-opacity='.45'/></linearGradient><linearGradient id='c'><stop offset='0' stop-color='#0bd3d3'/><stop offset='1' stop-color='#ff3d9e'/></linearGradient><linearGradient id='b' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#fff' stop-opacity='"+haze+"'/><stop offset='.8' stop-color='#fff' stop-opacity='0'/></linearGradient><mask id='k'><path d='M0 170Q800 -70 1600 170V300H0Z' fill='url(#b)'/></mask></defs>"
      "<rect width='1600' height='300' fill='url(#c)' mask='url(#k)'/><path d='M0 170Q800 -70 1600 170' fill='none' stroke='url(#a)' stroke-width='7' opacity='%.2f'/><path d='M0 170Q800 -70 1600 170' fill='none' stroke='url(#a)' stroke-width='1.8' opacity='%.2f'/>"%(.18*k,.85*k),'none')
def palm(col,op,flip=False,lean=70,h=900):
    cx,cy=300+lean,190; b=300
    trunk=f"M{b-13} {h}C{b-6} {h*.66:.0f} {cx-46} {h*.42:.0f} {cx-5} {cy}L{cx+7} {cy}C{cx-22} {h*.44:.0f} {b+18} {h*.68:.0f} {b+15} {h}Z"
    fr=''
    for ang,L in [(-172,235),(-150,250),(-122,215),(-92,185),(-62,205),(-34,245),(-10,240),(14,190),(166,185)]:
        a=math.radians(ang); ex,ey=cx+L*math.cos(a), cy+L*math.sin(a)*.72+L*.42
        mx,my=cx+L*.55*math.cos(a), cy+L*.62*math.sin(a)-L*.10
        N=15; pts=[]
        for i in range(N+1):
            t=i/N; pts.append(((1-t)**2*cx+2*t*(1-t)*mx+t*t*ex,(1-t)**2*cy+2*t*(1-t)*my+t*t*ey))
        up=[];dn=[]
        for i in range(1,N):
            (x0,y0),(x1,y1)=pts[i-1],pts[i+1]; dx,dy=x1-x0,y1-y0; n=math.hypot(dx,dy); dx/=n;dy/=n
            w=L*.17*math.sin(math.pi*(i/N)**.7)+3; x,y=pts[i]
            for s,l in((1,dn),(-1,up)):
                nx,ny=-dy*s,dx*s
                l.append((x+dx*3+nx*2,y+dy*3+ny*2)); l.append((x+dx*w*.75+nx*w*.8,y+dy*w*.75+ny*w*.8+w*.28)); l.append((x+dx*7+nx*2,y+dy*7+ny*2))
        P=[pts[0]]+up+[pts[-1]]+dn[::-1]
        fr+='M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in P)+'Z'
    t="transform='translate(660 0) scale(-1 1)'" if flip else ''
    return svg(660,h,f"<g fill='{col}' opacity='{op}' {t}><path d='{trunk}'/><path d='{fr}'/></g>",'xMidYMax meet')
def glow(p): return [f'radial-gradient({w}, {rgba(c,a)}, transparent 71%) fixed' for w,c,a in p['glow']]
def scene_arcade(p):
    if not p['dark']: return [grid('#b04fb0','#d0459a',.30)+' center bottom / 100% 36% no-repeat fixed', sun([(0,'#ffe08a'),(.5,'#ffa995'),(1,'#ff8fc8')],.70)+' center bottom / auto 100% no-repeat fixed',
      'radial-gradient(70vmax 34vmax at 50% 64%, rgba(255, 160, 205, 0.40), transparent 72%) fixed','linear-gradient(#e6dcfa, #fbe3f0 64%, #f3dcf0 64%, #fbeff7) fixed']
    return [grid('#ff7edb','#36f9f6',.20)+' center bottom / 100% 36% no-repeat fixed', sun([(0,'#fede5d'),(.5,'#f97e72'),(1,'#f92aad')],.34)+' center bottom / auto 100% no-repeat fixed',
      'radial-gradient(70vmax 34vmax at 50% 64%, rgba(249, 42, 173, 0.24), transparent 72%) fixed','radial-gradient(60vmax 42vmax at 88% -8%, rgba(54, 249, 246, 0.14), transparent 70%) fixed','linear-gradient(#1d1529, #32204b 64%, #241535 64%, #1d1129) fixed']
def scene_drive(p):
    d=p['dark']
    s=[palm(*(('#061422',.86) if d else ('#0b6b78',.30)))+' right max(-24vw, -7vh) bottom / auto min(90%, 135vw) no-repeat fixed',
       (water('#ff9ec4','#ffc48a',.42) if d else water('#ffffff','#fff1e0',.75))+' center bottom / 100% 36% no-repeat fixed',
       (skyline('#2b1747',.72,'#ffd9a0',.75) if d else skyline('#e88f9c',.34,'#ffffff',.55))+' center 60.44% / 100% 9% no-repeat fixed',
       sun([(0,'#ffd166'),(.55,'#ff8a5c'),(1,'#ff4f9a')] if d else [(0,'#fff0b8'),(1,'#ff9a80')],.32 if d else .62,cuts=False)+' center bottom / auto 100% no-repeat fixed']
    if d: s+=[stars(90,.75,3)+' center top / 100% 48% no-repeat fixed']
    s+=['radial-gradient(62vmin 40vmin at 50% 63%, '+(rgba('#ff8a5c',.16) if d else rgba('#ffffff',.55))+', transparent 72%) fixed']
    sky=[('#081630',''),('#1f1f4e',' 22%'),('#54295f',' 44%'),('#853b5c',' 57%'),('#9c4c58',' 64%'),('#17536c',' 64%'),('#0c3450',' 80%'),('#081c30','')] if d else \
        [('#86d9e6',''),('#c9e9e6',' 26%'),('#fbdcd3',' 46%'),('#ffbfae',' 64%'),('#6fd3d6',' 64%'),('#9be3df',' 80%'),('#c8efe9','')]
    s+=['linear-gradient('+', '.join((SKY if d else DAY)(c)+at for c,at in sky)+') fixed']
    return s
def scene_midnight(p):
    if not p['dark']: return glow(p)+['linear-gradient(#ece4fb, #f3ecfb 55%, #fbeaf5) fixed']
    return [stars(120,.62,9,'#e9dcff')+' center top / 100% 62% no-repeat fixed']+glow(p)+['linear-gradient(#1b1428, #261c36 55%, #2c1b3c) fixed']
def scene_blackout(p):
    if not p['dark']: return [arc(1,'#8c52ff','0')+' center bottom / 100% 30vmin no-repeat fixed','radial-gradient(80vmax 22vmin at 50% 100%, rgba(255, 61, 158, 0.13), transparent 75%) fixed','#ffffff']
    return [arc(.6)+' center bottom / 100% 30vmin no-repeat fixed','radial-gradient(70vmax 18vmin at 50% 100%, rgba(255, 61, 158, 0.12), transparent 75%) fixed','#000000']

def peaks(line,fill,op):
    # wireframe mountains, higher towards the sides
    import random; R=random.Random(8); n=26; W=1600; top=[]
    for i in range(n+1):
        far=abs(i/n-.5)*2; top.append((i*W/n,150-(18+120*far**1.2)*(R.uniform(.75,1.1) if i%2 else R.uniform(.25,.5))))
    mid=[(x+W/n/2,150-(150-(top[i][1]+top[i+1][1])/2)*.42) for i,(x,y) in enumerate(top[:-1])]
    P=lambda pts: 'L'.join(f'{x:.0f} {y:.0f}' for x,y in pts)
    d='M'+P(top)+'M'+P(mid)+''.join(f'M{x:.0f} {y:.0f}L{mid[i][0]:.0f} {mid[i][1]:.0f}L{top[i+1][0]:.0f} {top[i+1][1]:.0f}M{mid[i][0]:.0f} {mid[i][1]:.0f}L{x:.0f} 150M{mid[i][0]:.0f} {mid[i][1]:.0f}L{top[i+1][0]:.0f} 150' for i,(x,y) in enumerate(top[:-1]))
    return svg(W,150,f"<path d='M0 150L{P(top)}L{W} 150z' fill='{fill}'/><path d='{d}' fill='none' stroke='{line}' stroke-width='1.3' stroke-linejoin='round' opacity='{op}'/>",'none')
def bands(cols,op):
    # seventies-to-eighties stripes: along the bottom, then up through one round corner
    w=46; b=''
    for i,c in enumerate(cols):
        o=i*w; b+=f"<path d='M-20 {842-o}H{1040-0}A{300-o} {300-o} 0 0 0 {1340-o} 542V-20' stroke='{c}'/>"
    return svg(1600,900,f"<g fill='none' stroke-width='{w-8}' opacity='{op}'>{b}</g>",'xMidYMid slice')
def fans(col,op):
    # art deco scallops, one repeating tile
    ring=lambda x,y: ''.join(f'M{x-q} {y}a{q} {q} 0 0 1 {2*q} 0' for q in (58,44,30,16))
    return svg(120,60,f"<g fill='none' stroke='{col}' stroke-width='1.3' opacity='{op}'><path d='{ring(60,60)}'/></g>")
def sunburst(c1,c2,op,cx=800,h=900):
    ray=''
    for i in range(0,36,2):
        a,b=[math.pi*(1+k/36) for k in (i+.0,i+1.0)]; ray+=f'M{cx} {h}L{cx+1500*math.cos(a):.0f} {h+1500*math.sin(a):.0f}L{cx+1500*math.cos(b):.0f} {h+1500*math.sin(b):.0f}z'
    rings=''.join(f"<circle cx='{cx}' cy='{h}' r='{q}' fill='{c}' opacity='{o}'/>" for q,c,o in [(330,c2,.30),(262,c1,.34),(196,c2,.42),(130,c1,.55)])
    return svg(1600,h,f"<defs><radialGradient id='r' gradientUnits='userSpaceOnUse' cx='{cx}' cy='{h}' r='1050'><stop offset='.2' stop-color='#fff'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></radialGradient><mask id='q'><rect width='1600' height='{h}' fill='url(#r)'/></mask></defs><g opacity='{op}'><path d='{ray}' fill='{c1}' opacity='.30' mask='url(#q)'/>{rings}</g>",'xMidYMax slice')
def scene_after(p):
    if not p['dark']: return [skyline('#6f6090',.50,'#fff3d6',.85)+' center bottom / 100% 13% no-repeat fixed','radial-gradient(90vmax 34vmax at 50% 100%, rgba(255, 176, 140, 0.50), transparent 74%) fixed','linear-gradient(#dcd6ec, #ebe4f2 55%, #f7e4e2) fixed']
    return [skyline('#05030a',.95,'#ffcf8f',.42)+' center bottom / 100% 13% no-repeat fixed', stars(70,.42,9,'#e9dcff')+' center top / 100% 56% no-repeat fixed',
      'radial-gradient(80vmax 26vmax at 50% 100%, rgba(190, 44, 140, 0.24), transparent 72%) fixed','radial-gradient(70vmax 40vmax at 88% -10%, rgba(120, 80, 220, 0.14), transparent 72%) fixed','linear-gradient(#0d0916, #120c1e 60%, #1a0f26) fixed']
def scene_turbo(p):
    if not p['dark']: return [grid('#3f6fe0','#c04fc0',.28)+' center bottom / 100% 36% no-repeat fixed', peaks('#3f6fe0','#dbe5fb',.50)+' center 57.65% / 100% 15% no-repeat fixed',
      'radial-gradient(64vmax 26vmax at 50% 64%, rgba(240, 160, 230, 0.42), transparent 72%) fixed','linear-gradient(#d3e0fb, #e9e6fb 40%, #f6e0f4 64%, #dfe7fb 64%, #eef3fe) fixed']
    return [grid('#5f8dff','#ff7ad9',.24)+' center bottom / 100% 36% no-repeat fixed', peaks('#79b7ff','#0d1338',.42)+' center 57.65% / 100% 15% no-repeat fixed', stars(90,.5,5,'#dfe6ff')+' center top / 100% 50% no-repeat fixed',
      'radial-gradient(64vmax 26vmax at 50% 64%, rgba(222, 70, 200, 0.30), transparent 72%) fixed','linear-gradient(#090d28, #131a4c 40%, #2b2160 64%, #0f1540 64%, #090d28) fixed']
def scene_rewind(p):
    if not p['dark']: return [bands(['#d9482f','#ec8038','#f2bd4b','#2a9d8f'],.46)+' center / cover no-repeat fixed','linear-gradient(#f8f1e2, #f5ebd8) fixed']
    return [bands(['#d9482f','#ec8038','#f2bd4b','#2a9d8f'],.42)+' center / cover no-repeat fixed','radial-gradient(70vmax 46vmax at 14% 0%, rgba(42, 157, 143, 0.16), transparent 72%) fixed','linear-gradient(#111d27, #15242f 60%, #182933) fixed']
def scoops(cols,op):
    # soft round clouds in rows, like scoops in a gelato counter
    import random; R=random.Random(6); b=''
    for i,c in enumerate(cols):
        y=120+i*74; x=-80; g=''
        while x<1680: q=R.uniform(62,118); g+=f"<circle cx='{x:.0f}' cy='{y+q*.45:.0f}' r='{q:.0f}'/>"; x+=q*1.15
        b+=f"<g fill='{c}'>{g}<rect y='{y+50}' width='1600' height='400'/></g>"
    return svg(1600,460,f"<g opacity='{op}'>{b}</g>",'xMidYMax slice')
def swell(col,op):
    # calm water: fine lines that open up towards the viewer
    b=''
    for k in range(17):
        t=k/16; y=8+400*t**1.7; a=2+11*t; w=1600/(7-3*t); ph=-(k*137%int(w))
        d=f'M{ph:.0f} {y:.0f}q{w/4:.0f} {-2*a:.1f} {w/2:.0f} 0'; n=int((1600-ph)/(w/2))+1; d+=f't{w/2:.0f} 0'*n
        b+=f"<path d='{d}' stroke-width='{1+1.6*t:.1f}' opacity='{.35+.65*t:.2f}'/>"
    return svg(1600,420,f"<g fill='none' stroke='{col}' opacity='{op}'>{b}</g>",'none')
def launch(d=True):
    # long exposure of a rocket launch over the sea; by day a white plume
    a,b,c,hot,sea,pad=('#fff1d6','#ffb066','#c4a8ff','#ff9a4d','#080b16','#05070f') if d else ('#ffffff','#ffffff','#ffffff','#ffd2a0','#bcd3e4','#5f7690')
    path='M560 658C575 400 800 150 1640 30'
    return svg(1600,900,f"<defs><linearGradient id='t' x1='0' y1='1' x2='1' y2='0'><stop offset='0' stop-color='{a}'/><stop offset='.45' stop-color='{b}'/><stop offset='1' stop-color='{c}' stop-opacity='0'/></linearGradient><radialGradient id='p'><stop offset='0' stop-color='{a}' stop-opacity='.8'/><stop offset='.35' stop-color='{hot}' stop-opacity='.32'/><stop offset='1' stop-color='{hot}' stop-opacity='0'/></radialGradient></defs>"
      f"<ellipse cx='560' cy='660' rx='330' ry='150' fill='url(#p)'/><g fill='none' stroke='url(#t)' stroke-linecap='round'>"+''.join(f"<path d='{path}' stroke-width='{w}' opacity='{o}'/>" for w,o in ([(16,.12),(6,.28),(2.2,.8)] if d else [(34,.35),(20,.45),(9,.8)]))+"</g>"
      f"<path d='M-600 660H2200V900H-600z' fill='{sea}'/><path d='M-600 660H2200' stroke='{b}' stroke-width='1.2' opacity='.4'/><path d='M530 668h60M518 680h84M536 694h50M508 712h100M530 734h66M516 760h90' stroke='{b}' stroke-width='3' stroke-linecap='round' opacity='{.38 if d else .7}'/><path d='M466 660v-34h7v34zM482 660v-52h9v52zM498 660v-26h7v26z' fill='{pad}'/>",'xMidYMid slice')
def ripples(col,op,seed=3,step=190):
    # sunlight on the bottom of a pool: a loose net of rounded cells
    import random; R=random.Random(seed); W,H=1600,1000; pt={}
    def v(i,j):
        if (i,j) not in pt: pt[i,j]=(i*step*.5+R.uniform(-.17,.17)*step,j*step*.29+R.uniform(-.13,.13)*step)
        return pt[i,j]
    b=''
    for row in range(-1,int(H/(step*.87))+2):
        for col_ in range(-1,int(W/step)+2):
            ox=col_*2+(row%2); oy=row*3
            c=[v(ox,oy+1),v(ox+1,oy),v(ox+2,oy+1),v(ox+2,oy+3),v(ox+1,oy+4),v(ox,oy+3)]; mx=sum(x for x,_ in c)/6; my=sum(y for _,y in c)/6
            c=[(mx+(x-mx)*.93,my+(y-my)*.93) for x,y in c]; m=[((c[k][0]+c[(k+1)%6][0])/2,(c[k][1]+c[(k+1)%6][1])/2) for k in range(6)]
            d=f'M{m[5][0]:.0f} {m[5][1]:.0f}'+''.join(f'Q{c[k][0]:.0f} {c[k][1]:.0f} {m[k][0]:.0f} {m[k][1]:.0f}' for k in range(6))+'z'
            b+=f"<path d='{d}' stroke-width='{R.uniform(2.5,8):.1f}' opacity='{R.uniform(.35,1):.2f}'/>"
    return svg(W,H,f"<g fill='none' stroke='{col}' opacity='{op}'>{b}</g>",'xMidYMid slice')
def scene_gelato(p):
    d=p['dark']
    return [scoops(['#4a4672','#5a4a70','#6a4e6c','#3d5560'] if d else ['#e3dcfb','#fbdcec','#ffe6d6','#d6f3ea'],.62 if d else .85)+' center bottom / max(100%, 1100px) 46% no-repeat fixed',
      ('linear-gradient(#22203a, #2f2b4a 60%, #3a3154) fixed' if d else 'linear-gradient(#dfe9fd, #f0e9fb 50%, #fde8f0) fixed')]
def scene_pier(p):
    d=p['dark']
    return [swell('#a9d3da' if d else '#4d7f8c',.20 if d else .26)+' center bottom / 100% 44% no-repeat fixed',
      ('linear-gradient(#14171b, #1d2228 56%, #1b2a30) fixed' if d else 'linear-gradient(#f3f5f6, #e8edf0 56%, #d6e6ea) fixed')]
def scene_liftoff(p):
    if not p['dark']: return [launch(False)+' center / cover no-repeat fixed','linear-gradient(#b9d3ee, #d9e6f3 45%, #fbe6d2 73%) fixed']
    return [launch()+' center / cover no-repeat fixed', stars(110,.6,13,'#fff3e0')+' center top / 100% 62% no-repeat fixed','linear-gradient(#090c18, #151a33 48%, #3a2a3c 73%, #0a0d18 74%) fixed']
def scene_pool(p):
    d=p['dark']
    return [ripples('#8fe6ff' if d else '#ffffff',.13 if d else .55)+' center / cover no-repeat fixed', ripples('#c9f6ff' if d else '#ffffff',.07 if d else .30,8,330)+' center / cover no-repeat fixed',
      'radial-gradient(60vmax 46vmax at 78% 12%, '+('rgba(60, 200, 235, 0.24)' if d else 'rgba(255, 255, 255, 0.50)')+', transparent 72%) fixed',
      ('linear-gradient(160deg, #0a4560, #073a55 45%, #04263a) fixed' if d else 'linear-gradient(160deg, #a9e6ef, #8edbe9 45%, #76cbe2) fixed')]
def scene_south(p):
    d=p['dark']
    return [sunburst(*(('#e8634c','#e9a06a',.30) if d else ('#f79a86','#ffd9b8',.50)))+' center bottom / cover no-repeat fixed', fans('#ffd2c8' if d else '#2f8f84',.045 if d else .07)+' center top / 120px 60px fixed',
      ('linear-gradient(#1d2b33, #2b1c2c 46%, #45202f) fixed' if d else 'linear-gradient(#cdeee4, #e9f5ec 44%, #fde3d6) fixed')]

# ---------- one palette, as Home Assistant variables ----------
def colours(p, glass, scene):
    c=p['c']; d=p['dark']; L=p['line']; W='#ffffff'
    hi,ha,e2,e2a,e3,e3a=p['edge']
    n=[mix(p['deep'],W,t) if d else mix(p['deep'],W,t) for t in (.03,.12,.22,.32,.42,.52,.63,.73,.82,.91,.96)]
    nk='05 10 20 30 40 50 60 70 80 90 95'.split()
    if d: n[1]=mix(p['card'],p['deep'],.35); n[2]=mix(p['card'],W,.07); n[3]=mix(p['card'],W,.16); n[8]=p['ink2']
    if not d: n[0]=mix(p['deep'],'#000000',.6); n[1]=mix(p['deep'],'#000000',.42)
    P=p['primary']; base=p['card'] if d else p['deep']
    ramp=[mix(base,P,.18),mix(base,P,.27),mix(base,P,.52),mix(base,P,.74),mix(P,p['deep'],.23) if d else P,P if d else mix(P,W,.10),p['soft'] if d else mix(P,W,.22),mix(P,W,.52 if d else .45),mix(P,W,.68),mix(P,W,.84),mix(P,W,.93)]
    if not d: ramp[0:4]=[mix(p['deep'],P,t) for t in (.3,.45,.65,.85)]
    flat=lambda a: rgba(L,a)
    o=[]
    A=lambda k,v,note='': o.append((k,v,note))
    S=lambda t: o.append((None,t,''))
    S('Main colours')
    A('primary-color',P,'buttons, switches, selected items'); A('accent-color',p['accent'],'counters and highlights'); A('text-accent-color',p['onaccent'])
    A('bc-glass-color',p['glass'],'colour of the glass itself')
    S('Glass light and shadow')
    A('bc-edge',f"inset 1px 1px 0.5px -0.5px {rgba(hi,ha)}, inset -1px -1px 0.5px -0.5px {rgba(e2,e2a)}, inset 0 0 0 1px {rgba(e3,e3a)}, inset 0 14px 22px -18px {rgba(W,.16 if d else .7)}, inset 0 0 36px {rgba(W,.045 if d else .30)}")
    A('bc-media-solid','0.70' if d else '0.86','how solid media cards are, needs card-mod or UIX')
    A('bc-shadow',f"0 10px 28px -14px {rgba(p['shadow'],.55 if d else .28)}")
    A('dialog-box-shadow',f"var(--bc-edge), 0 30px 80px -20px {rgba(p['shadow'],.9 if d else .5)}")
    A('ha-dialog-scrim-backdrop-filter','brightness(62%)' if d else 'brightness(90%) saturate(130%)')
    A('app-header-background-color',rgba(mix(p['bg'],p['side'],.3),.82) if glass else p['side'])
    A('app-header-border-bottom',f"1px solid {rgba(p['soft'],.16)}")
    A('app-header-edit-background-color',rgba(mix(p['bg'],P,.35),.9)); A('app-header-text-color',p['ink']); A('app-header-edit-text-color',p['ink']); A('app-theme-color',p['side'])
    A('ha-dialog-surface-background',rgba(mix(p['card'],p['bg'],.3) if d else '#fffaf8',.76) if glass else p['raised'])
    A('wa-color-surface-raised',p['raised'],'menus have no blur, so they stay solid')
    S('Page background')
    A('bc-background',', '.join((scene(p) if scene else glow(p))+([] if scene else [p['bg']])))
    A('bc-panel-background',', '.join(glow(p)+[p['bg']]))
    S('Text')
    for k,v in [('primary-text-color',p['ink']),('secondary-text-color',p['ink2']),('text-primary-color',W),('text-light-primary-color',W),('disabled-text-color',p['mute']),('disabled-color',mix(p['mute'],p['card'],.25))]: A(k,v)
    S('Surfaces and lines')
    for k,v in [('primary-background-color',p['bg']),('secondary-background-color',p['bg2']),('card-background-color',p['card']),('dark-primary-color',mix(P,p['deep'],.2)),('light-primary-color',p['soft']),('divider-color',flat(.14)),('outline-color',flat(.20)),('outline-hover-color',flat(.34)),('scrollbar-thumb-color',rgba(p['soft'],.35)),('ha-section-background-color',rgba(p['glass'],.40) if d else 'rgba(255, 255, 255, 0.55)'),('ha-tooltip-background-color',n[3] if d else p['ink']),('ha-tooltip-text-color',W)]: A(k,v)
    S('Neon colours, Home Assistant picks device colours from these' if d else 'Colours, Home Assistant picks device colours from these')
    for k,v in dict(red='red',pink='pink',purple='purple',**{'deep-purple':'violet'},indigo='indigo',blue='blue',**{'light-blue':'sky'},cyan='cyan',teal='teal',green='green',**{'light-green':'leaf'},lime='lime',yellow='yellow',amber='amber',orange='orange',**{'deep-orange':'coral'}).items(): A(k+'-color',c[v])
    A('grey-color',p['inactive']); A('error-color',c['red']); A('warning-color',c['orange']); A('success-color',c['green']); A('info-color',c['blue'])
    for i,k in enumerate(['pink','cyan','amber','violet','orange','green','blue','coral']): A(f'graph-color-{i+1}',c[k])
    A('state-icon-color',mix(p['ink2'],p['inactive'],.4)); A('state-inactive-color',p['inactive']); A('mush-rgb-disabled',', '.join(str(round(x*255)) for x in rgb(p['inactive']))); A('state-switch-active-color',c['pink']); A('state-media_player-active-color',c['purple']); A('state-climate-heat-color',c['orange'])
    S('Sidebar')
    for k,v in [('sidebar-background-color',p['side']),('sidebar-text-color',p['ink2']),('sidebar-icon-color',p['inactive']),('sidebar-selected-text-color',p['ink']),('sidebar-selected-icon-color',p['soft'])]: A(k,v)
    A('bc-pill',f"linear-gradient(100deg, {rgba(P,.24 if d else .12)}, {rgba(p['second'],.12)})")
    S('Switches and forms')
    sw={'background-color':flat(.16),'background-color-hover':flat(.26),'border-color':flat(.30),'thumb-background-color':p['ink2'] if d else W,'thumb-background-color-hover':W,'checked-background-color':P,'checked-background-color-hover':mix(P,W,.14),'checked-border-color':p['soft'],'checked-border-color-hover':p['soft'],'checked-thumb-background-color':W,'checked-thumb-background-color-hover':W}
    for k,v in sw.items(): A('ha-switch-'+k,v)
    A('ha-color-form-background',flat(.13) if d else flat(.07)); A('ha-color-form-background-hover',flat(.22) if d else flat(.12)); A('ha-color-form-background-disabled',flat(.07) if d else flat(.04))
    S('Tinted greys and soft button colours')
    for k,v in zip(nk,n): A('ha-color-neutral-'+k,v)
    for k,v in zip(nk,ramp): A('ha-color-primary-'+k,v)
    S('Code editor')
    for k,v in dict(keyword='amber',operator='amber',variable='pink',builtin='cyan',atom='coral',number='coral',string='orange',tag='green',meta='cyan',attribute='amber',property='pink',type='red').items(): A('codemirror-'+k,c[v])
    A('codemirror-comment',p['inactive'])
    return o

def shared(name,glass,amount):
    knobs=[('ha-card-border-radius','14px','corner size of cards'),('bc-glass-amount',f'{amount}%' if glass else '88%','0% is clear glass, 100% is solid')]
    if glass: knobs+=[('bc-glass-blur','22px','higher is frostier')]
    knobs+=[('bc-device-glow','34%','light around tiles that are on, needs card-mod or UIX, 0% is off')]
    out='  # ----- Style options: safe to change -----------------------------------------\n'
    out+=''.join(f'  {k}: "{v}"'.ljust(38)+f'# {n}\n' for k,v,n in knobs)
    tag=name.lower().replace(' ','_')          # YAML anchors must be unique within the file
    out+=f'''
  # ----- How the glass is built ------------------------------------------------
  ha-card-background: "color-mix(in srgb, var(--bc-glass-color) var(--bc-glass-amount), transparent)"
  ha-card-backdrop-filter: "{'blur(var(--bc-glass-blur)) saturate(145%)' if glass else 'none'}"
  ha-card-box-shadow: "var(--bc-edge), var(--bc-shadow)"
  ha-card-border-width: "0px"
  ha-card-border-color: "transparent"
  app-header-backdrop-filter: "{'blur(20px) saturate(130%)' if glass else 'none'}"
  ha-dialog-surface-backdrop-filter: "{'blur(30px) saturate(135%)' if glass else 'none'}"
  ha-dialog-border-radius: "20px"
  ha-view-footer-box-shadow: "var(--bc-edge), var(--bc-shadow)"
  lovelace-background: "var(--bc-background)"
  ha-panel-background: "var(--bc-panel-background)"

  # ----- Shapes ----------------------------------------------------------------
  ha-tile-icon-border-radius: "10px"
  feature-border-radius: "10px"
  ha-section-border-radius: "18px"
  mush-icon-border-radius: "10px"
  mush-control-border-radius: "10px"
  bubble-border-radius: "var(--ha-card-border-radius)"
  bubble-main-background-color: "var(--ha-card-background)"
  bubble-secondary-background-color: "color-mix(in srgb, var(--primary-text-color) 8%, transparent)"
  bubble-accent-color: "var(--primary-color)"
  bubble-icon-border-radius: "10px"
  bubble-sub-button-border-radius: "10px"
  bubble-box-shadow: "var(--bc-edge), var(--bc-shadow)"
  bubble-pop-up-border-radius: "var(--ha-dialog-border-radius)"
  bubble-pop-up-main-background-color: "var(--ha-dialog-surface-background)"
  ha-tooltip-border-radius: "8px"
  ha-card-header-font-size: "20px"
  ha-switch-thumb-border-color: "transparent"
  ha-switch-thumb-border-color-hover: "transparent"
  ha-switch-checked-thumb-border-color: "transparent"
  ha-switch-checked-thumb-border-color-hover: "transparent"

  # ----- Extras, only active with card-mod or UI eXtension (UIX) installed -----
  card-mod-theme: "{name}"
  uix-theme: "{name}"
  uix-card: &{tag}_card |
    ha-card.active {{
      background:
        linear-gradient(100deg, color-mix(in srgb, var(--tile-color) calc(var(--bc-device-glow) / 2), transparent), color-mix(in srgb, var(--tile-color) calc(var(--bc-device-glow) / 6), transparent)),
        var(--ha-card-background);
      box-shadow:
        var(--bc-edge),
        inset 0 0 0 1px color-mix(in srgb, var(--tile-color) calc(var(--bc-device-glow) * 0.6), transparent),
        0 6px 26px -10px color-mix(in srgb, var(--tile-color) var(--bc-device-glow), transparent);
    }}
    ha-card.active ha-tile-icon {{
      filter: drop-shadow(0 0 7px color-mix(in srgb, var(--tile-color) var(--bc-device-glow), transparent));
    }}
    mushroom-shape-icon[style*="--icon-color"] {{
      filter: drop-shadow(0 0 7px color-mix(in srgb, var(--icon-color, transparent) var(--bc-device-glow), transparent));
    }}
    .background:has(.color-block) {{
      opacity: var(--bc-media-solid);
    }}
  card-mod-card: *{tag}_card
  uix-sidebar: &{tag}_sidebar |
    ha-list-item-button {{
      --ha-border-radius-sm: 10px;
    }}
    ha-list-item-button.selected {{
      background: var(--bc-pill);
      box-shadow: var(--bc-edge), 0 4px 14px -10px var(--primary-color);
    }}
  card-mod-sidebar: *{tag}_sidebar
'''
    return out
def block(items):
    s=''
    for k,v,n in items:
        if k is None: s+=f'\n      # {v}\n'
        else:
            v=v.replace('\\','')
            q="'"+v.replace("'","''")+"'" if '"' in v else f'"{v}"'
            s+=f'      {k}: {q}'+(f'  # {n}' if n else '')+'\n'
    return s.lstrip('\n')

T=[('Biscayne Midnight','Violet night with a neon glow and faint stars.',dict(light=MIDDAY,dark=MIDNIGHT),True,scene_midnight),
('Biscayne Arcade','Violet night with a striped sun and a neon grid.',dict(light=ARCDAY,dark=MIDNIGHT),True,scene_arcade),
('Biscayne Flamingo','Miami pink and aqua. Follows your light or dark setting.',dict(light=MDAY,dark=MNIGHT),True,None),
('Biscayne Ocean Drive','Miami beach with palms and a low sun. Follows your light or dark setting.',dict(light=MDAY,dark=MNIGHT),True,scene_drive),
('Biscayne Blackout','True black with a neon horizon, for OLED screens.',dict(light=BLACKDAY,dark=BLACKOUT),True,scene_blackout),
('Biscayne After Dark','Almost black, with a hint of violet and a sleeping skyline.',dict(light=AFTERDAY,dark=AFTER),True,scene_after),
('Biscayne Turbo','Electric blue night with wireframe mountains and a neon grid.',dict(light=TURBODAY,dark=TURBO),True,scene_turbo),
('Biscayne Rewind','Retro stripes in red, orange, yellow and teal, like an old video tape.',dict(light=REWDAY,dark=REWIND),True,scene_rewind),
('Biscayne South Beach','Art deco sunburst in coral and mint. Follows your light or dark setting.',dict(light=SBDAY,dark=SBNIGHT),True,scene_south),
('Biscayne Gelato','Soft pastels, like an ice cream counter. Follows your light or dark setting.',dict(light=GELDAY,dark=GELNIGHT),True,scene_gelato),
('Biscayne Pier','Calm greys with one touch of aqua over still water. Follows your light or dark setting.',dict(light=PIERDAY,dark=PIERNIGHT),True,scene_pier),
('Biscayne Liftoff','A night launch from the Space Coast, in amber and lilac.',dict(light=LIFTDAY,dark=LIFTOFF),True,scene_liftoff),
('Biscayne Poolside','Clear glass over rippling pool water. Follows your light or dark setting.',dict(light=POOLDAY,dark=POOLNIGHT),True,scene_pool),
('Biscayne Midnight Lite','Midnight without blur, for slower wall tablets.',dict(dark=MIDNIGHT),False,None),
('Biscayne Flamingo Lite','Flamingo without blur, for slower wall tablets.',dict(light=MDAY,dark=MNIGHT),False,None)]
RELEASE=('Midnight','Ocean Drive','Blackout','After Dark','Arcade','Turbo','Rewind','South Beach','Gelato','Pier','Liftoff','Poolside')      # the styles in the published theme, in this order
def theme(name,desc,modes,glass,scene):
    amount=60 if scene is scene_drive else 50 if scene is scene_arcade else next(reversed(modes.values()))['amount']
    s=f'# {desc}\n{name}:\n'+shared(name,glass,amount)+'\n  # ----- Colours ----------------------------------------------------------------\n  modes:\n'
    for m,p in modes.items():
        s+=f'    {m}:\n'+(f'      bc-glass-amount: "{p["amount"]}%"  # glass looks better a little fuller in daylight\n' if m=='light' and glass else '')+block(colours(p,glass,scene))
    return s
if __name__=='__main__':
    # build.py <folder>: one file with the released styles. build.py <folder> all: one file per style.
    os.makedirs(OUT,exist_ok=True); note='Part of Biscayne, liquid glass themes for Home Assistant. Tested on 2026.12.'
    if sys.argv[2:]==['all']:
        for t in T: open(f"{OUT}/{t[0].lower().replace(' ','_')}.yaml",'w').write(f'# {t[0]}\n# {note}\n\n'+theme(*t))
    else:
        pick=[next(t for t in T if t[0]=='Biscayne '+n) for n in RELEASE]
        open(f'{OUT}/biscayne.yaml','w').write('# Biscayne\n# Liquid glass themes for Home Assistant. Tested on 2026.12.\n# Made by source/build.py. Every style below is its own entry in the theme list.\n\n'+'\n\n'.join(theme(*t) for t in pick))
