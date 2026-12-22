import sys,os
from pathlib import Path
W=Path(__file__).resolve().parent
sys.path[:0]=[str(W),os.getcwd(),str(Path.cwd()/'GPT_SoVITS')]
import appdirs
if os.name=='nt':
    appdirs._get_win_folder=lambda name: str(W/'home')
import yaml,soundfile as sf,numpy as np
from TTS_infer_pack.TTS import TTS,TTS_Config
def load(weights=None):
    cfg=yaml.safe_load(Path('GPT_SoVITS/configs/tts_infer.yaml').read_text(encoding='utf8'))
    cfg['custom']=dict(cfg['v2Pro'],device='cpu',is_half=False)
    if weights:
        cfg['custom'].update(t2s_weights_path=str(weights[0]),vits_weights_path=str(weights[1]))
    path=W/'temp'/'cpu.yaml'
    path.write_text(yaml.safe_dump(cfg),encoding='utf8')
    return TTS(TTS_Config(str(path)))
def say(model,audio,prompt,source,text,target,out):
    opts=dict(text=text,text_lang='all_'+target,ref_audio_path=str(audio),prompt_text=prompt,prompt_lang='all_'+source,text_split_method='cut5',batch_size=1,parallel_infer=False,seed=42,speed_factor=1.0)
    sr,x=next(model.run(opts))
    x=np.asarray(x,dtype=np.float32)
    if len(x)<sr*.2 or not np.isfinite(x).all() or not abs(x).max():raise RuntimeError('No valid audio')
    from scipy.signal import resample_poly
    x=resample_poly(x,48000,sr)
    x=x*(0.88/abs(x).max())
    sf.write(str(out),np.column_stack((x,x)),48000,subtype='PCM_16')
    print(out,len(x)/48000,flush=True)
if __name__=='__main__':
    m=load()
    for lang,prompt,text in [('yue','呢幾個字都表達唔到我想講嘅意思。','大家好，今日好開心見到你哋。'),('zh','开放时间早上九点至下午五点。','大家好，今天很高兴见到你们。')]:
        say(m,W/'asr'/(lang+'.wav'),prompt,lang,text,lang,W/'output'/(lang+'.wav'))
