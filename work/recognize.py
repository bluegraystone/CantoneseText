from pathlib import Path
import sys,os,re
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W/'asrlib'))
import sherpa_onnx as so
import soundfile as sf
def recognize(path,lang='auto'):
    os.chdir(W/'asr')
    asr=so.OfflineRecognizer.from_sense_voice(model='model.int8.onnx',tokens='tokens.txt',num_threads=4,language=lang,use_itn=True)
    samples,sr=sf.read(path,always_2d=True,dtype='float32')
    output=[]
    for i in range(0,len(samples),sr*25):
        s=asr.create_stream()
        s.accept_waveform(sr,samples[i:i+sr*25].mean(axis=1))
        asr.decode_stream(s)
        output.append(re.sub(r'<\|.*?\|>','',s.result.text).strip())
    return ''.join(output)
if __name__=='__main__':print(recognize(Path(sys.argv[1]).resolve(),sys.argv[2]))
