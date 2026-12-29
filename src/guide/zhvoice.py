# 中文旁白：文字 → 台灣讀音的注音 → Kokoro（Apache-2.0）合成
import warnings; warnings.filterwarnings('ignore')
import logging; logging.getLogger('jieba').setLevel(logging.ERROR)
import re,numpy as np,onnxruntime as ort,jieba
from opencc import OpenCC
from pypinyin import load_phrases_dict
from misaki import zh
D='/home/claude/tts/kokoro-multi-lang-v1_1/'
CC=OpenCC('tw2s')
# 台灣讀音，和引擎預設不同的才寫
TW={'假别':'jià bié','调假':'diào jià','换调假':'huàn diào jià','当天':'dāng tiān','讯息':'xùn xí','储存':'chú cún','告诉':'gào sù','名字':'míng zì','时候':'shí hòu','这里':'zhè lǐ','哪里':'nǎ lǐ','早上':'zǎo shàng','上面':'shàng miàn','下面':'xià miàn','多少':'duō shǎo','旁边':'páng biān','右边':'yòu biān','进来':'jìn lái','回来':'huí lái','送出':'sòng chū','勾勾':'gōu gōu','打勾':'dǎ gōu','勾好':'gōu hǎo','特休':'tè xiū','事假':'shì jià','病假':'bìng jià','销假':'xiāo jià','请假':'qǐng jià','请好假':'qíng hǎo jià','误餐费':'wù cān fèi','便当':'biàn dāng','待核准':'dài hé zhǔn','补登':'bǔ dēng','补订':'bǔ dìng','餐别':'cān bié','付钱':'fù qián','算给':'suàn gěi','外包':'wài bāo','绑定码':'bǎng dìng mǎ','绑定':'bǎng dìng','越南文':'yuè nán wén','时数':'shí shù','休假日':'xiū jià rì','结束日':'jié shù rì','开始日':'kāi shǐ rì','连结':'lián jié','加号':'jiā hào','减号':'jiǎn hào','月报':'yuè bào','假':'jià','都':'dōu','还':'hái','调':'diào','不一样':'bù yí yàng','代理人':'dài lǐ rén','记住':'jì zhù','自己改':'zì jí gǎi','请好':'qíng hǎo'}
for k in TW: jieba.add_word(k,freq=10**7 if len(k)>1 else None,tag='n')
def en(t): return {'line':'lˈIn'}.get(t.strip().lower(),'')
G=zh.ZHG2P(version='1.1',en_callable=en)
load_phrases_dict({k:[[p] for p in v.split()] for k,v in TW.items()}) # 要在引擎載入自己的字典之後
# 台灣很少唸輕聲：只留助詞
def neutral(self,word,pos,finals):
    if word in ('日子','我的','你的','自己的') or word[-1] in '吧呢啊嘛的地得了着们': finals[-1]=finals[-1][:-1]+'5'
    return finals
for o in (G,getattr(G,'frontend',None)):
    tm=getattr(o,'tone_modifier',None)
    if tm is not None: type(tm)._neural_sandhi=neutral
TOK={}
for l in open(D+'tokens.txt',encoding='utf-8'):
    a=l.rstrip('\n'); k,v=a.rsplit(' ',1); TOK[k if k else ' ']=int(v)
S=ort.SessionOptions(); S.intra_op_num_threads=2; M=ort.InferenceSession(D+'model.onnx',S,providers=['CPUExecutionProvider'])
V=np.fromfile(D+'voices.bin',dtype=np.float32).reshape(103,510,1,256)
def text(t): return re.sub(r'[「」]','',CC.convert(t))
def phon(t): return G(text(t))[0]
def ids(p):
    miss=[c for c in p if c not in TOK]
    return [TOK[c] for c in p if c in TOK],miss
def say(t,sid,speed=1.0,style=None):
    p=phon(t); i,miss=ids(p)
    if miss: print('沒有的音',miss,p)
    a=M.run(None,{'tokens':np.array([[0]+i+[0]],dtype=np.int64),'style':V[sid][min(len(i),509)] if style is None else style[min(len(i),509)],'speed':np.array([speed],dtype=np.float32)})[0]
    return np.asarray(a).reshape(-1),24000
if __name__=='__main__':
    import sys; sys.path.insert(0,'/home/claude/guide')
    from voice import ZH
    for c,d in ZH.items():
        for k,t in d.items(): p=phon(t); print(k,p,ids(p)[1] or '')
