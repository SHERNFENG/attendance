# 旁白合成：voice.py 的稿 → 一句一個 wav（out/voice/語言/段落.代號.wav）和長度表 voice.json
# 用法：voice_make.py zh [聲音編號] [速度]   或   voice_make.py vi
import sys,os,json,hashlib,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/tts'); sys.path.insert(0,'/home/claude/guide')
from voice import ZH,VI
lang=sys.argv[1]; OUT=f'/home/claude/guide/out/voice/{lang}'; os.makedirs(OUT,exist_ok=True); J='/home/claude/guide/voice.json'
SR=44100
def trim(a,sr):
    w=int(sr*.01); e=np.array([np.sqrt((a[i:i+w]**2).mean()) for i in range(0,len(a)-w,w)]); on=np.where(e>.006)[0]
    if not len(on): return a
    return a[max(0,on[0]*w-int(sr*.04)):min(len(a),(on[-1]+1)*w+int(sr*.12))]
def level(a,sr):
    # 每一句音量一樣大：有聲部分 -19 dBFS，最高不超過 0.9
    w=int(sr*.03); e=np.array([np.sqrt((a[i:i+w]**2).mean()) for i in range(0,len(a)-w,w)]); v=e[e>.02]; r=np.sqrt((v**2).mean()) if len(v) else .05
    a=a*(10**(-19/20)/r); p=np.abs(a).max()
    if p>.9: a=np.tanh(a/ .9*1.05)*.9/np.tanh(1.05*p/.9) if p<1.6 else a*.9/p
    n=int(sr*.008); a=a.copy(); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n); return a
def resample(a,sr):
    if sr==SR: return a
    import torch,torchaudio
    return torchaudio.functional.resample(torch.from_numpy(a.astype(np.float32)),sr,SR).numpy()
if lang=='zh':
    import zhvoice as Z
    sid=int(sys.argv[2]) if len(sys.argv)>2 else 3; sp=float(sys.argv[3]) if len(sys.argv)>3 else .95; tag=f'zh{sid}@{sp}'; say=lambda t:Z.say(t,sid,sp); src=ZH; key=lambda t:Z.phon(t)
else:
    from piper import PiperVoice,SynthesisConfig
    P=PiperVoice.load('/home/claude/tts/vits-piper-vi_VN-vais1000-medium/vi_VN-vais1000-medium.onnx'); sp=1.08; tag=f'vi-vais@{sp}'; src=VI
    def vt(t): return t.replace('LINE','Lai').replace('link','linh').replace('menu','me nu')
    key=vt
    def say(t):
        c=[x for x in P.synthesize(vt(t),SynthesisConfig(length_scale=sp,noise_scale=.5,noise_w_scale=.6))]; sr=c[0].sample_rate; gap=np.zeros(int(sr*.28),dtype=np.float32); o=[]
        for x in c: o+=[trim(x.audio_float_array,sr),gap]
        return np.concatenate(o[:-1]),sr
d=json.load(open(J)) if os.path.exists(J) else {}; d.setdefault(lang,{}); n=0
for clip,s in src.items():
    d[lang].setdefault(clip,{})
    for k,t in s.items():
        h=hashlib.sha1((tag+key(t)).encode()).hexdigest()[:10]; f=f'{OUT}/{clip}.{k}.wav'; o=d[lang][clip].get(k)
        if o and o['h']==h and os.path.exists(f): continue
        a,sr=say(t); a=level(resample(trim(np.asarray(a,dtype=np.float64),sr),sr),SR); sf.write(f,a.astype(np.float32),SR,subtype='PCM_16'); d[lang][clip][k]=dict(h=h,ms=round(len(a)/SR*1000)); n+=1
        json.dump(d,open(J,'w'),ensure_ascii=False,indent=1)
tot={c:round(sum(x['ms'] for x in v.values())/1000,1) for c,v in d[lang].items()}
print(tag,'新做',n,'句；每段旁白總長（秒）',tot)
