from pathlib import Path
import sys,tempfile
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w))
import studio as ui
with tempfile.TemporaryDirectory(dir=w/'temp') as tmp:
    ui.W=Path(tmp)
    (ui.W/'roles').mkdir()
    for lang,key in ui.langs.items():
        p=str(w/'asr'/(key+'.wav'))
        ui.W=w
        tx=ui.listen(p,lang)
        ui.W=Path(tmp)
        assert tx
        print(ui.register(key,p,lang,tx),tx)
    assert ui.roles()==['yue','zh']
    print('roles ok')
