import json,os,subprocess,sys,numpy as np,re
from kokoro_onnx import Kokoro
SR=24000;FR=576;B=144
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
os.makedirs('out',exist_ok=True)
def say(t,v,s=1.0):
    t=t.replace('café','cafe').replace('P.E.','P E')
    a,_=k.create(t,voice=v,speed=s,lang='en-gb' if v[0]=='b' else 'en-us')
    a=np.asarray(a,dtype=np.float32)
    i=np.where(np.abs(a)>0.008)[0]
    a=a[max(0,i[0]-480):i[-1]+1920]
    r=np.sqrt(np.mean(a**2));a=a*(0.085/r);m=np.abs(a).max()
    if m>.97:a*=.97/m
    return a
def enc(a):
    a=np.concatenate([a,np.zeros((-len(a))%FR+FR*2,dtype=np.float32)])
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','48k','-reservoir','0','-write_xing','0','-id3v2_version','0','-f','mp3','-'],input=a.tobytes(),capture_output=True)
    assert not p.stderr,p.stderr
    assert len(p.stdout)%B==0,len(p.stdout)
    return p.stdout
class F:
    def __init__(s):s.b=b''
    def add(s,a):
        e=enc(a);o=len(s.b)//B;s.b+=e;return [o,len(e)//B]
def sections(p):
    cur=None
    for l in open(p,encoding='utf8').read().split('\n'):
        if l.startswith('@'):
            if cur:yield cur
            cur=[l[1:].split('|'),[]]
        elif l.strip():cur[1].append(l)
    yield cur
LR=[];IV=[]
def dump():json.dump(dict(beep=beepc,LR=LR,IV=IV),open('out/data.json','w'),ensure_ascii=False,separators=(',',':'))
t=np.arange(int(.22*SR))/SR
beep=np.sin(2*np.pi*880*t)*.22*np.minimum(1,np.minimum(t/.01,(t[-1]-t)/.05).clip(0))
f=F();c=f.add(beep.astype(np.float32));s=enc(np.zeros(FR*40,dtype=np.float32));f.b+=s[B*20:B*21]
beepc=c;open('out/fx.mp3','wb').write(f.b)
for h,ls in sections('lr.txt'):
    f=F();v=h[3];o=dict(id=h[0],t=h[1],setup=h[2],tip=h[4],items=[]);o['a']=f.add(say(h[2],v))
    for l in ls:
        en,ko=l.split('|');ch=en.split(' / ');full=' '.join(ch)
        o['items'].append(dict(en=full,ko=ko,a=f.add(say(full,v)),ch=[[x,f.add(say(x,v,.93))] for x in ch] if len(ch)>1 else []))
    open(f'out/lr-{h[0]}.mp3','wb').write(f.b);LR.append(o);dump();print(h[0],len(f.b),flush=True)
IVV=['af_heart','am_michael','af_bella','am_fenrir']
for n,(h,ls) in enumerate(sections('iv.txt')):
    f=F();v=IVV[n%2];q=IVV[3-n%2-(0)] if n%2==0 else 'af_bella'
    o=dict(id=h[0],t=h[1],setup=h[2],tip=h[3],ex=[],qs=[]);o['a']=f.add(say(h[2],q));raw=[]
    for l in ls:
        if l[0]=='+':o['ex'].append(l[1:].split('|'))
        elif l[0]=='?':
            a=l[1:].split('|');raw.append((a,[]))
        else:raw[-1][1].append(l.split('|',1))
    for a,ss in raw:
        sp=.92;cl=[say(x,v,sp) for _,x in ss]
        d=lambda:sum(len(c) for c in cl)/SR+.22*len(cl)
        d0=d()
        if d0>43.8:
            sp=.92*d0/43;cl=[say(x,v,sp) for _,x in ss]
        w=sum(len(x.split()) for _,x in ss)
        o['qs'].append(dict(ty=a[0],q=a[1],ko=a[2],cue=a[3].split(' → '),qa=f.add(say(a[1],q)),s=[[r,x,f.add(c)] for (r,x),c in zip(ss,cl)],w=w))
        print(h[0],a[0],'words',w,'t0 %.1f'%d0,'sp %.2f'%sp,'t %.1f'%d(),flush=True)
    open(f'out/iv-{h[0]}.mp3','wb').write(f.b);IV.append(o);dump()
json.dump(dict(beep=beepc,LR=LR,IV=IV),open('out/data.json','w'),ensure_ascii=False,separators=(',',':'))
print('DONE',flush=True)
