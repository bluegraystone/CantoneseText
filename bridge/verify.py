import os,sys,threading,urllib.request as u,urllib.error,tempfile,base64,json,subprocess,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import server as s
real=s.W
def post(op,**d):
    req=u.Request(s.url+'/v1/'+op,json.dumps(d).encode(),{'Authorization':'Bearer '+s.TOKEN,'Content-Type':'application/json'})
    with u.urlopen(req,timeout=300) as r:
        return json.load(r) if r.headers.get_content_type()=='application/json' else r.read()
def enc(raw):return base64.b64encode(raw).decode()
with tempfile.TemporaryDirectory(dir=real/'temp') as tmp:
    s.W=s.studio.W=Path(tmp)
    for folder in ['temp','roles','output']:(s.W/folder).mkdir()
    def listen(p,lang):
        return subprocess.check_output([sys.executable,'-X','utf8',str(real/'recognize.py'),p,s.studio.langs[lang]],encoding='utf8').strip()
    s.studio.listen=listen
    s.TOKEN=s.secrets.token_urlsafe()
    http=s.ThreadingHTTPServer(('127.0.0.1',0),s.Handler)
    s.host='127.0.0.1:'+str(http.server_port)
    s.url='http://'+s.host
    threading.Thread(target=http.serve_forever,daemon=True).start()
    try:
        try:u.urlopen(s.url+'/v1/roles',b'{}')
        except urllib.error.HTTPError as e:assert e.code==403
        else:raise AssertionError
        for lang in ['zh','yue']:
            data=enc((real/'asr'/(lang+'.wav')).read_bytes())
            t=post('asr',data=data,lang=lang)['text']
            print('ASR',t)
            assert post('create',data=data,role=lang,text=t,lang=lang,consent=True)['role']==lang
            assert post('material',data=data,role=lang,text=t,lang=lang,consent=True)['count']==1
            assert (s.W/'training_data'/lang/'train.list').read_text(encoding='utf8').strip().split('|')[1:]==[lang,lang.upper(),t]
        z=post('export',role='zh')
        post('import',data=enc(z),role='副本',consent=True)
        assert post('preview',role='副本')==post('preview',role='zh')
        assert len(post('roles')['roles'])==3
        for args in [dict(role='zh',consent=True),dict(role='未知',consent=False),dict(role='../x',consent=True)]:
            try:post('import',data=enc(z),**args)
            except urllib.error.HTTPError as e:assert e.code==400
            else:raise AssertionError
        print('ROLE PASS',len(z))
        for lang,ref,line in [('yue','zh','今天我们一起喝茶。'),('zh','yue','我哋今日一齊飲茶。')]:
            line=post('rewrite',lang=lang,text=line)['text']
            raw=post('speak',role=ref,lang=lang,text=line)
            x,sr=s.audio(raw,60)
            assert sr==48000
            print('WAV PASS',lang,line,len(x)/sr)
        print('ALL PASS')
    finally:http.shutdown();http.server_close()
