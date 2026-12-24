import os,sys,json,io,base64,re,tempfile,secrets,webbrowser,threading,zipfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
HERE=Path(__file__).resolve().parent
W=Path(os.environ['W'])
sys.path.insert(0,str(W))
import studio,soundfile as sf,numpy as np
CORE=W
W=HERE/'data'
studio.W=W
for folder in ('roles','output','temp'): (W/folder).mkdir(parents=True,exist_ok=True)
def listen(audio,lang):
    import subprocess
    return subprocess.check_output([sys.executable,'-X','utf8',str(CORE/'recognize.py'),str(audio),studio.langs[lang]],encoding='utf8').strip()
studio.listen=listen
LANG={'zh':'普通话','yue':'粤语'}
TOKEN=os.environ.get('CT_SESSION') or secrets.token_urlsafe(24)
lock=threading.Lock()
device='cpu'
def configure_gpu():
    global device
    import torch
    if not torch.cuda.is_available():return
    import engine,yaml
    def load(weights=None):
        cfg=yaml.safe_load(Path('GPT_SoVITS/configs/tts_infer.yaml').read_text(encoding='utf8'))
        cfg['custom']=dict(cfg['v2Pro'],device='cuda',is_half=False)
        if weights:
            cfg['custom'].update(t2s_weights_path=str(weights[0]),vits_weights_path=str(weights[1]))
        with tempfile.NamedTemporaryFile(dir=W/'temp',suffix='.yaml',mode='w',encoding='utf8',delete=False) as f:
            yaml.safe_dump(cfg,f)
        try:return engine.TTS(engine.TTS_Config(f.name))
        finally:Path(f.name).unlink(missing_ok=True)
    engine.load=load
    device='cuda'
def check(ok,msg):
    if not ok: raise ValueError(msg)
def rewrite(t,lang):
    pairs=[('今天想给大家介绍','今日想同大家介紹'),('为什么','點解'),('多少钱','幾多錢'),('上班','返工'),('喜欢','鍾意'),('产品','產品'),('我是','我係'),('现在','依家'),('没空','唔得閒'),('待会儿','陣間'),('给你打电话','打電話畀你'),('谢谢','多謝'),('请帮我','唔該幫我'),('我们','我哋'),('你们','你哋'),('他们','佢哋'),('没有','冇'),('不是','唔係'),('什么','乜嘢'),('今天','今日'),('明天','聽日'),('一起','一齊'),('喝茶','飲茶'),('来上班','嚟返工')]
    if lang=='zh':
        pairs=[('而家','现在'),('唔得闲','没空'),('点解','为什么'),('嚟返工','来上班'),('钟意','喜欢'),('几多钱','多少钱'),('打电话俾你','给你打电话'),('阵间','待会儿'),('一齐','一起'),('饮茶','喝茶')]+[(b,a) for a,b in pairs]
    for a,b in sorted(pairs,key=lambda p:-len(p[0])):
        t=t.replace(a,b)
    return t
def audio(raw,limit):
    try:
        with sf.SoundFile(io.BytesIO(raw)) as f:
            check(f.format=='WAV' and f.channels<=2 and 8000<=f.samplerate<=96000 and 0<f.frames<=limit*f.samplerate,'请检查 WAV 格式、采样率和时长')
            x=f.read(dtype='float32',always_2d=True).mean(axis=1)
            check(np.isfinite(x).all() and np.max(abs(x))>0.0001,'录音无效或静音')
            return x,f.samplerate
    except RuntimeError: raise ValueError('无法读取 WAV')
def run(op,d):
    global device
    name=d.get('role','')
    lang=d.get('lang','zh')
    t=d.get('text','').strip()
    check(lang in LANG and len(t)<=3000,'语言应为 zh 或 yue，每次最多 3000 字')
    roles=W/'roles'
    if op=='translate':
        import subprocess,gc
        check(bool(t),'请输入文字或选择录音')
        studio.model=None
        gc.collect()
        if device=='cuda':
            import torch
            torch.cuda.empty_cache()
        models=Path(os.environ.get('CT_TRANSLATION_DIR',str(HERE/'models')))
        check((models/('zh-yue' if lang=='yue' else 'yue-zh')/'model.bin').exists(),'请先安装所选方向的本地翻译组件')
        payload=json.dumps(dict(text=t,target=lang,folder=str(models))).encode()
        result=subprocess.run([sys.executable,'-X','utf8',str(HERE/'translate.py')],input=payload,stdout=subprocess.PIPE,timeout=1800)
        check(result.returncode==0,'本机翻译失败，请检查模型及运行内存')
        return json.loads(result.stdout)
    if op=='roles':
        return dict(roles=studio.roles(),device=device)
    if op=='rewrite': return dict(text=rewrite(t,lang))
    if op in ('speak','export','preview'):
        if op=='speak' and not name:
            import engine
            ref=CORE/'asr'/(lang+'.wav')
            check(ref.exists(),'请先添加已授权角色或安装默认参考音')
            if studio.model is None or studio.model[0]!='default':
                studio.model=None
                studio.model=('default',engine.load())
            prompt='开放时间早上九点至下午五点。' if lang=='zh' else '呢幾個字都表達唔到我想講嘅意思。'
            chunks=[]
            with tempfile.TemporaryDirectory(dir=W/'temp') as folder:
                f=Path(folder)/'result.wav'
                for line in re.findall(r'[^。！？!?\n]+[。！？!?]*',t):
                    for i in range(0,len(line),64):
                        part=line[i:i+64].strip()
                        if not part:continue
                        engine.say(studio.model[1],ref,prompt,lang,part,lang,f)
                        x,sr=sf.read(f,dtype='float32')
                        chunks.append(x.mean(axis=1))
            check(len(chunks)>0,'请输入文稿')
            buf=io.BytesIO()
            sf.write(buf,np.concatenate(chunks),sr,format='WAV')
            if device=='cpu':
                import gc
                studio.model=None
                gc.collect()
            return buf.getvalue(),'audio/wav'
        check(name in studio.roles(),'请先选择已授权角色')
        p=roles/name
        if op=='speak':
            check(t and re.search(r'\w',t),'请输入文稿')
            parts=[v for v in re.findall(r'.{1,110}(?:[。！？!?]|$)|.{1,110}',t) if v.strip()]
            if not parts:raise ValueError('请输入文稿')
            if len(parts)>1:
                chunks=[]
                for part in parts:
                    x,sr=sf.read(studio.speak(name,part,LANG[lang]))
                    chunks.append(x)
                buf=io.BytesIO()
                sf.write(buf,np.concatenate(chunks),sr,format='WAV')
                return buf.getvalue(),'audio/wav'
            path=Path(studio.speak(name,t,LANG[lang]))
            return path.read_bytes(),'audio/wav'
        raw=p.with_suffix('.wav').read_bytes()
        if op=='preview':return raw,'audio/wav'
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            z.writestr('reference.wav',raw)
            z.writestr('prompt.json',p.with_suffix('.json').read_bytes())
        return buf.getvalue(),'application/zip'
    check(op in ('asr','create','import','material'),'不支持的操作')
    raw=base64.b64decode(d['data'],validate=True)
    if op=='import':
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            check(sorted(z.namelist())==['prompt.json','reference.wav'] and sum(i.file_size for i in z.infolist())<9000000,'只支持本工具的快速声音包')
            lang,t=json.loads(z.read('prompt.json'))
            raw=z.read('reference.wav')
    x,sr=audio(raw,300 if op=='asr' else 10)
    if op=='material':
        check(name in studio.roles() and re.fullmatch(r'[\w-]{1,32}',name),'请先选角色')
        check(d.get('consent') is True and 3<=len(x)/sr<=10 and t and not re.search(r'[|\r\n]',t),'请确认授权，提供 3–10 秒原声和单行原文')
        folder=W/'training_data'/name
        folder.mkdir(parents=True,exist_ok=True)
        clip=folder/(secrets.token_hex(12)+'.wav')
        with clip.open('xb') as h:sf.write(h,x,sr,format='WAV')
        with (folder/'train.list').open('a',encoding='utf8') as h:
            h.write(f'{clip.as_posix()}|{name}|{lang.upper()}|{t}\n')
        return dict(role=name,count=len(list(folder.glob('*.wav'))))
    with tempfile.TemporaryDirectory(dir=W/'temp') as folder:
        path=Path(folder)/'clip.wav'
        sf.write(path,x,sr)
        if op=='asr':return dict(text=studio.listen(path,LANG[lang]))
        check(d.get('consent') is True,'请确认声音使用授权')
        check(lang in LANG and isinstance(t,str) and 0<len(t.strip())<=500,'请检查参考原文')
        check(re.fullmatch(r'[\w-]{1,32}',name) and not (roles/(name+'.wav')).is_reserved() and not any((roles/(name+s)).exists() for s in ('.wav','.ckpt','.pth','.json')),'名称无效或已存在，请换名')
        return dict(role=studio.register(name,str(path),LANG[lang],t))
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,obj,status=200):
        if isinstance(obj,tuple): body,mime=obj
        else:body,mime=json.dumps(obj,ensure_ascii=False).encode(),'application/json'
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def valid(self):
        return self.headers.get('Host')==host and self.headers.get('Origin',url)==url
    def do_GET(self):
        if not self.valid() or self.path!='/':return self.reply({},403)
        self.reply(((HERE/'index.html').read_bytes(),'text/html; charset=utf-8'))
    def do_POST(self):
        if not self.valid() or not secrets.compare_digest(self.headers.get('Authorization','').encode(),('Bearer '+TOKEN).encode()):return self.reply({},403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            check(0<n<=34000000 and self.path.startswith('/v1/'),'请求格式或大小错误')
            self.connection.settimeout(60)
            data=json.loads(self.rfile.read(n))
            check(isinstance(data,dict),'需要 JSON 对象')
            with lock: result=run(self.path[4:],data)
        except (ValueError,KeyError,TypeError,AttributeError,zipfile.BadZipFile) as e:
            return self.reply(dict(error=str(e)[:160]),400)
        except Exception as e:
            print(type(e).__name__,str(e)[:200])
            return self.reply(dict(error='运行失败，请查看引擎窗口，显存不足可改用 CPU'),500)
        self.reply(result)
if __name__=='__main__':
    for folder in ('roles','output','temp'): (W/folder).mkdir(exist_ok=True)
    if 'gpu' in sys.argv:configure_gpu()
    host='127.0.0.1:17861'
    url='http://'+host
    server=ThreadingHTTPServer(('127.0.0.1',17861),Handler)
    print('CantoneseText',device,url)
    if '--headless' not in sys.argv:
        old=os.environ.copy()
        try:
            for k in ('USERPROFILE','HOME','TEMP','TMP'):
                if old.get('CT_ORIG_'+k):os.environ[k]=old['CT_ORIG_'+k]
                elif k=='HOME':os.environ.pop(k,None)
            webbrowser.open(url+'/#'+TOKEN)
        finally:
            for k in ('USERPROFILE','HOME','TEMP','TMP'):os.environ[k]=old[k]
    else:check(os.environ.get('CT_SESSION'),'请设置 CT_SESSION')
    server.serve_forever()
