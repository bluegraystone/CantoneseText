import sys,os,subprocess,json,uuid,re
from pathlib import Path
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))

import soundfile as sf
model=None
langs={'普通话':'zh','粤语':'yue'}
def listen(audio,lang):
    if not audio: raise ValueError('请先录音或上传音频')
    return subprocess.check_output([sys.executable,'-X','utf8',str(W/'recognize.py'),str(audio),langs[lang]],encoding='utf8').strip()
def roles():
    return sorted(p.stem for p in (W/'roles').glob('*.json'))
def register(name,audio,lang,script):
    name=name.strip()
    if not re.fullmatch(r'[\w-]{1,32}',name) or name.casefold() in [s.casefold() for s in roles()]: raise ValueError('请用新的角色名，限中文、字母、数字、下划线和短横线')
    if not audio or not script.strip(): raise ValueError('请提供授权录音和对应原文')
    x,sr=sf.read(audio,always_2d=True)
    if not len(x) or abs(x).max()<0.0001: raise ValueError('参考录音没有声音')
    if not 3<=len(x)/sr<=10: raise ValueError('录音须为 3 至 10 秒')
    f=W/'roles'/(name+'.json')
    with f.open('x',encoding='utf8') as h:
        sf.write(str(f.with_suffix('.wav')),x.mean(axis=1),sr)
        json.dump([langs[lang],script.strip()],h,ensure_ascii=False)
    return name
def rewrite(text,target):
    pairs=[('很高兴','好開心'),('今天','今日'),('你们','你哋'),('我们','我哋'),('他们','佢哋'),('见到','見到'),('这里','呢度'),('哪里','邊度'),('什么','乜嘢'),('没有','冇'),('怎么','點樣'),('谢谢','多謝'),('晚上','夜晚'),('明天','聽日'),('昨天','尋日'),('不是','唔係')]
    for a,b in pairs:
        if target=='粤语':text=text.replace(a,b)
        else:text=text.replace(b,a)
    return text
def speak(name,text,target):
    global model
    if name not in roles() or not text.strip():raise ValueError('请选择角色并输入文字')
    p=W/'roles'/(name+'.json')
    source,prompt=json.loads(p.read_text(encoding='utf8'))
    from engine import load,say
    weights=(p.with_suffix('.ckpt'),p.with_suffix('.pth'))
    if any(x.exists() for x in weights) and not all(x.is_file() for x in weights):
        raise ValueError('专属权重必须同时包含同名 .ckpt 和 .pth')
    key=weights if all(x.is_file() for x in weights) else None
    if model is None or model[0]!=key:
        model=None
        model=(key,load(key))
    out=W/'output'/(uuid.uuid4().hex+'.wav')
    say(model[1],p.with_suffix('.wav'),prompt,source,text,langs[target],out)
    return str(out)
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import threading,queue,winsound
def main(test=False):
    root=tk.Tk()
    if test:root.withdraw()
    root.title('CantoneseText  ·  本地配音')
    root.geometry('760x615')
    root.minsize(700,575)
    root.option_add('*Font','{Microsoft YaHei UI} 10')
    style=ttk.Style()
    style.theme_use('clam')
    style.configure('TButton',padding=(12,6),font=('Microsoft YaHei UI',10))
    style.configure('Go.TButton',background='#126b60',foreground='white')
    style.map('Go.TButton',background=[('active','#0c5048')])
    root.configure(bg='#f4f6f7')
    status=tk.StringVar(value='就绪 · 首次合成需要加载模型')
    current=tk.StringVar(value=next(iter(roles()),''))
    recording=[None]
    busy=[False]
    output=[None]
    tasks=queue.Queue()
    def row(parent):
        f=tk.Frame(parent,bg='#f4f6f7')
        f.pack(fill='x',padx=20,pady=6)
        return f
    def label(f,s):
        tk.Label(f,text=s,bg='#f4f6f7',fg='#213843').pack(side='left',padx=(0,8))
    def btn(f,s,fn,go=False):
        b=ttk.Button(f,text=s,command=fn,style='Go.TButton' if go else 'TButton')
        b.pack(side='left',padx=(0,7))
        return b
    def combo(f,values,width=9,var=None):
        c=ttk.Combobox(f,state='readonly',width=width,values=list(values),textvariable=var)
        if values and not c.get():c.current(0)
        c.pack(side='left',padx=(0,12))
        return c
    def box(parent,h):
        t=tk.Text(parent,height=h,wrap='word',padx=12,pady=8,relief='solid',borderwidth=1,undo=True)
        t.pack(fill='both',expand=True,padx=20,pady=4)
        return t
    def replace(t,s):
        t.delete('1.0','end');t.insert('1.0',s)
    def run(msg,fn,done):
        if busy[0] or recording[0]:return messagebox.showinfo('提示','请先结束录音或等待当前任务完成')
        busy[0]=True;status.set(msg)
        def job():
            try:tasks.put((done,fn(),None))
            except Exception as ex:tasks.put((None,None,str(ex)))
        threading.Thread(target=job,daemon=True).start()
    def pump():
        if not tasks.empty():
            done,value,error=tasks.get();busy[0]=False
            if error is not None:
                status.set('操作失败');messagebox.showerror('操作失败',error)
            else:
                status.set('完成');done(value)
        root.after(120,pump)
    def audio_controls(f,lang,t):
        path=tk.StringVar()
        def choose():
            p=filedialog.askopenfilename(filetypes=[('音频','*.wav *.flac *.ogg')])
            if p:path.set(p);status.set(Path(p).name)
        def mic():
            if busy[0]:return
            try:
                if recording[0]:
                    stream,data,owner=recording[0]
                    if owner!=button:return messagebox.showinfo('提示','请先停止另一处录音')
                    stream.stop();stream.close();recording[0]=None;button.config(text='录音')
                    import numpy as np
                    p=W/'temp'/(uuid.uuid4().hex+'.wav')
                    sf.write(str(p),np.concatenate(data),16000)
                    path.set(str(p));status.set('录音已就绪，可点击识别')
                else:
                    import sounddevice as sd
                    data=[]
                    stream=sd.InputStream(channels=1,samplerate=16000,callback=lambda x,*a:data.append(x.copy()))
                    stream.start();recording[0]=(stream,data,button);button.config(text='停止录音');status.set('正在录音…')
            except Exception as e:messagebox.showerror('录音失败',str(e))
        def transcribe():
            a,l=path.get(),lang.get()
            if t.get('1.0','end').strip() and not messagebox.askyesno('确认','用听写结果替换当前文字？'):return
            run('正在听写…',lambda:listen(a,l),lambda s:replace(t,s))
        btn(f,'选择文件',choose);button=btn(f,'录音',mic);btn(f,'识别',transcribe)
        return path
    top=row(root)
    tk.Label(top,text='CantoneseText',font=('Segoe UI',18,'bold'),bg='#f4f6f7',fg='#126b60').pack(side='left',padx=(0,16))
    label(top,'配音角色')
    sel=combo(top,roles(),17,current)
    btn(top,'打开输出目录',lambda:os.startfile(str(W/'output')))
    tabs=ttk.Notebook(root);tabs.pack(fill='both',expand=True,padx=15,pady=6)
    a,b=[tk.Frame(tabs,bg='#f4f6f7') for _ in range(2)]
    tabs.add(a,text='  文字与语音配音  ');tabs.add(b,text='  添加角色  ')
    f=row(a);label(f,'口述语言');il=combo(f,langs)
    text=box(a,9);audio_controls(f,il,text)
    f=row(a);label(f,'输出语言');target=combo(f,['粤语','普通话'])
    btn(f,'词表改写',lambda:replace(text,rewrite(text.get('1.0','end-1c'),target.get())))
    label(f,'默认保留原文，改写后请校对')
    def generate():
        args=current.get(),text.get('1.0','end-1c'),target.get()
        def done(p):
            output[0]=p;status.set('已生成 '+Path(p).name)
        run('正在合成，请稍候…',lambda:speak(*args),done)
    f=row(a);btn(f,'生成 WAV',generate,True)
    btn(f,'试听',lambda:winsound.PlaySound(output[0],winsound.SND_FILENAME|winsound.SND_ASYNC) if output[0] else None)
    btn(f,'停止',lambda:winsound.PlaySound(None,0))
    f=row(b);label(f,'角色名');name=ttk.Entry(f,width=22);name.pack(side='left')
    f=row(b);label(f,'录音语言');sl=combo(f,langs)
    label(row(b),'请选择本人或已授权的 3–10 秒清晰录音，在下方填写或识别并校对原文。')
    script=box(b,6);ref=audio_controls(f,sl,script)
    def save():
        args=name.get(),ref.get(),sl.get(),script.get('1.0','end-1c')
        def done(n):
            sel.configure(values=roles());current.set(n);tabs.select(a);status.set('角色已保存 · '+n)
        run('保存中…',lambda:register(*args),done)
    btn(row(b),'保存角色并配音',save,True)
    if not roles():tabs.select(b)
    tk.Label(root,textvariable=status,bg='#f4f6f7',fg='#126b60').pack(pady=8)
    pump()
    if test:
        root.update();root.destroy();print('UI OK');return
    root.mainloop()
if __name__=='__main__':main('--test' in sys.argv)
