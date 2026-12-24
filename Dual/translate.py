import os,sys,json,re,time
from pathlib import Path
os.environ['CUDA_VISIBLE_DEVICES']='-1'
def translate(text,target,folder):
 import ctranslate2 as ct,sentencepiece as sp
 from opencc import OpenCC
 key='zh-yue' if target=='yue' else 'yue-zh'
 root=Path(folder)/key
 prefix='translate mandarin to cantonese: ' if target=='yue' else 'translate cantonese to mandarin: '
 tok=sp.SentencePieceProcessor(model_proto=(root/'spiece.model').read_bytes())
 conv=OpenCC('s2hk' if target=='zh' else 't2s')
 finish=OpenCC('s2hk' if target=='yue' else 't2s')
 trans=ct.Translator(str(root),device='cpu',compute_type='int8',inter_threads=1,intra_threads=4)
 parts=[]
 for s in re.findall(r'[^。！？!?\n]+[。！？!?]*',text):
  s=s.strip()
  while len(s)>48:
   k=max(s.rfind(c,0,48) for c in '，,；;、')
   k=k+1 if k>15 else 48
   parts.append(s[:k]);s=s[k:]
  if s:parts.append(s)
 if not parts:raise ValueError('empty')
 result=[]
 for start in range(0,len(parts),4):
  batch=parts[start:start+4]
  tokens=[tok.encode(prefix+conv.convert(s),out_type=str)+['</s>'] for s in batch]
  for s,r in zip(batch,trans.translate_batch(tokens,beam_size=4,max_decoding_length=100,repetition_penalty=1.0)):
   v=finish.convert(tok.decode(r.hypotheses[0])).strip()
   if target=='yue':
    for src,dst in [('哩個','呢個'),('冇來','冇嚟'),('待陣','陣間'),('來返工','嚟返工'),('俾你打電話','打電話畀你')]:v=v.replace(src,dst)
   if target=='zh':v=v.replace('朝早','早上').replace('阵间','待会儿').replace('听日','明天')
   if not re.search('[一-鿿a-zA-Z0-9]',v):raise ValueError('empty translation')
   if v[-1] not in '。？！?!，,；;':v+=s[-1] if s[-1] in '。？！?!，,；;' else '。'
   result.append(v)
 return '\n'.join(result)
if __name__=='__main__':
 import psutil
 t=time.time()
 data=json.loads(sys.stdin.buffer.read())
 value=translate(**data)
 stats=psutil.Process().memory_info()
 sys.stdout.buffer.write(json.dumps(dict(text=value,seconds=round(time.time()-t,2),peak=stats.peak_wset//1048576),ensure_ascii=False).encode())
