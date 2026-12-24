from pathlib import Path
import sys,os,tempfile
W=Path(__file__).resolve().parent
root=Path.cwd()
sys.path[:0]=[str(root),str(root/'GPT_SoVITS')]
import faulthandler
if '--test' in sys.argv:faulthandler.dump_traceback_later(25)
import appdirs
appdirs._get_win_folder=lambda key:str(W/'home')
os.environ['GRADIO_ANALYTICS_ENABLED']='False'
os.environ['is_share']='False'
source=(root/'webui.py').read_text(encoding='utf8')
for old,new in [('server_name="0.0.0.0"','server_name="127.0.0.1"'),('tmp = os.path.join(now_dir, "TEMP")','tmp = '+repr(tempfile.mkdtemp(dir=W/'temp')))]:
    if old not in source:raise RuntimeError('Unexpected upstream webui.py version')
    source=source.replace(old,new)
source=source.replace('server_port=webui_port_main,','server_port=9847,')
if '--test' in sys.argv:
    source=source.split('    app.queue().launch(')[0]+'\nprint("Training UI built",len(app.blocks))\n'
sys.argv=['webui.py','zh_CN']
exec(compile(source,'webui.py','exec'),{'__name__':'__main__','__file__':str(root/'webui.py')})
