import sys,os,subprocess,json,uuid,re
from pathlib import Path
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
from engine import load,say
import gradio as gr
import soundfile as sf
model=None
langs={'普通话':'zh','粤语':'yue'}
def listen(audio,lang):
    if not audio: raise gr.Error('请先录音或上传音频')
    return subprocess.check_output([sys.executable,'-X','utf8',str(W/'recognize.py'),str(audio),langs[lang]],encoding='utf8').strip()
def roles():
    return sorted(p.stem for p in (W/'roles').glob('*.json'))
def register(name,audio,lang,script):
    name=name.strip()
    if not re.fullmatch(r'[\w-]{1,32}',name) or name in roles(): raise gr.Error('请用新的角色名，限中文、字母、数字、下划线和短横线')
    if not audio or not script.strip(): raise gr.Error('请提供授权录音和对应原文')
    x,sr=sf.read(audio,always_2d=True)
    if not 3<=len(x)/sr<=10: raise gr.Error('录音须为 3 至 10 秒')
    f=W/'roles'/(name+'.json')
    with f.open('x',encoding='utf8') as h:
        sf.write(str(f.with_suffix('.wav')),x.mean(axis=1),sr)
        json.dump([langs[lang],script.strip()],h,ensure_ascii=False)
    return gr.Dropdown(choices=roles(),value=name)
def rewrite(text,target):
    pairs=[('很高兴','好開心'),('今天','今日'),('你们','你哋'),('我们','我哋'),('他们','佢哋'),('见到','見到'),('这里','呢度'),('哪里','邊度'),('什么','乜嘢'),('没有','冇'),('怎么','點樣'),('谢谢','多謝'),('晚上','夜晚'),('明天','聽日'),('昨天','尋日'),('不是','唔係')]
    for a,b in pairs:
        if target=='粤语':text=text.replace(a,b)
        else:text=text.replace(b,a)
    return text
def speak(name,text,target):
    global model
    if name not in roles() or not text.strip():raise gr.Error('请选择角色并输入文字')
    p=W/'roles'/(name+'.json')
    source,prompt=json.loads(p.read_text(encoding='utf8'))
    if model is None:model=load()
    out=W/'output'/(uuid.uuid4().hex+'.wav')
    say(model,p.with_suffix('.wav'),prompt,source,text,langs[target],out)
    return str(out)
with gr.Blocks(title='CantoneseText') as demo:
    gr.Markdown('# CantoneseText · 本地配音')
    with gr.Row():
        with gr.Column():
            role=gr.Dropdown(roles(),label='已保存角色')
            with gr.Accordion('添加角色 · 免训练复刻',open=not roles()):
                n=gr.Textbox(label='新角色名称')
                ref=gr.Audio(type='filepath',format='wav',label='已授权的干净录音 · 3 至 10 秒')
                src=gr.Radio(list(langs),value='粤语',label='录音语言')
                tx=gr.Textbox(label='参考录音原文，请校对')
                gr.Button('识别原文').click(listen,[ref,src],tx)
                gr.Button('保存角色').click(register,[n,ref,src,tx],role)
        with gr.Column():
            with gr.Accordion('语音输入 · 可选',open=False):
                inp=gr.Audio(type='filepath',format='wav',label='口述配音内容')
                il=gr.Radio(list(langs),value='普通话',label='口述语言')
                gr.Button('听写到文案').click(listen,[inp,il],outputs=(box:=gr.Textbox(render=False,lines=4,label='配音文案')))
            box.render()
            target=gr.Radio(list(langs),value='粤语',label='输出语言')
            gr.Button('可选 · 按常用词表改写，请校对').click(rewrite,[box,target],box)
            btn=gr.Button('生成配音',variant='primary')
            out=gr.Audio(label='试听与下载',type='filepath')
            btn.click(speak,[role,box,target],out,concurrency_limit=1)
demo.queue().launch(server_name='127.0.0.1',server_port=7876,share=False,inbrowser=False,allowed_paths=[str(W/'output')])
