from pathlib import Path
import sys, subprocess
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
from engine import load,say
model=load()
for src,dest,line in [('zh','yue','今日天氣好好，我哋一齊去飲茶啦。'),('yue','zh','今天天气很好，我们一起去喝茶吧。')]:
    ref=W/'asr'/(src+'.wav')
    def listen(path):
        return subprocess.check_output([sys.executable,'-X','utf8',str(W/'recognize.py'),str(path),'auto'],encoding='utf8').strip()
    prompt=listen(ref)
    out=W/'output'/(src+'-to-'+dest+'.wav')
    say(model,ref,prompt,src,line,dest,out)
    print(src,dest,prompt,listen(out),flush=True)
