"""Transcribe generated avatar audio with real word timestamps; runtime credentials only."""
import json,subprocess,os,sys,time
from pathlib import Path
import requests
from settings import ROOT,REPO,CFG,LANGUAGES
# Quem transcreve é a variável central (Nei, 22/12/2026): INEMA_TRANSCRICAO_MOTOR (whisper-local | groq | gemini), _MODELO e _RESERVA, no
# ambiente ou no ~/.config/inema/modelos.env (painel do exb). Reserva vazia = falhou, para. Sem a variável, vale o "transcriber" da
# config e, sem ele, o Whisper local: a Groq (serviço externo, pode cobrar) nunca entra por omissão.
MODELO_PADRAO={'whisper-local':'large-v3','groq':'whisper-large-v3','gemini':'gemini-transcribe-1'}
def central(nome):
 if nome in os.environ:return os.environ[nome].strip()
 p=Path(os.environ.get('INEMA_MODELOS_ENV') or Path.home()/'.config/inema/modelos.env')
 try:linhas=p.read_text().splitlines()
 except OSError:return ''
 return next((l.split('=',1)[1].strip() for l in reversed(linhas) if l.startswith(nome+'=')),'')
def plano():
 """[(motor, modelo), ...]: o principal e, só se estiver definida, a reserva."""
 # EXPLICA_TRANSCRITOR passa por cima de tudo (2.41.18, caixa Docker da VPS sem GPU: "residente" = o Whisper da
 # 127.0.0.1:7871, o mesmo do rtex/r7ex, hoje Groq turbo).
 fixo=os.environ.get('EXPLICA_TRANSCRITOR');dono=central('INEMA_TRANSCRICAO_MOTOR')
 if fixo:return [(fixo,CFG.get('whisper_model') or MODELO_PADRAO.get(fixo,''))]
 motor=dono or CFG.get('transcriber') or 'whisper-local'
 r=[(motor,(central('INEMA_TRANSCRICAO_MODELO') if dono else '') or (CFG.get('whisper_model') if motor=='whisper-local' else '') or MODELO_PADRAO.get(motor,''))]
 reserva=central('INEMA_TRANSCRICAO_RESERVA')
 if reserva:
  m,_,mod=reserva.partition(':');r.append((m,mod or MODELO_PADRAO.get(m,'')))
 for m,_ in r:
  if m not in ('whisper-local','groq','gemini','residente'):raise ValueError('Motor de transcrição desconhecido: '+repr(m))
 return r
def local(audio,language,modelo='large-v3'):
 """Whisper on this machine; one process at a time (GB10 unified memory)."""
 import fcntl,gc
 with open('/tmp/explicavideos-whisper.lock','w') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  import whisper,torch
  model=whisper.load_model(modelo)
  opts=dict(language=language,word_timestamps=True,condition_on_previous_text=False,initial_prompt=CFG.get('whisper_prompt','Nei Maldaner, INEMA.'))
  get=lambda r,off=0:[{'word':w['word'].strip(),'start':float(w['start'])+off,'end':float(w['end'])+off} for s in r['segments'] for w in s.get('words',[]) if w['word'].strip()]
  try:
   r=model.transcribe(str(audio),**opts);words=get(r)
   # It can also stretch one word over the skipped window ("sozinha." 31.5-59.0 s, nivel-ia-lives4-b,
   # 13/11/2026), which hides the gap: clamp words longer than 3 s so the span below gets re-transcribed.
   for w in words:
    if w['end']-w['start']>3:w['end']=w['start']+.8
   # Whisper on the full file sometimes skips whole 30 s windows (after short lines like "Agora pause.");
   # the same span transcribes fine alone, but only from some start points. Re-transcribe every gap > 3 s
   # from up to three starts (+0, +1.5, +3 s), keep the richest result and splice the words in.
   pcm=whisper.load_audio(str(audio));end=len(pcm)/16000;edges=[0.0]+[x for w in words for x in (w['start'],w['end'])]+[end]
   for a,b in [(edges[i],edges[i+1]) for i in range(0,len(edges),2) if edges[i+1]-edges[i]>3]:
    extra=[]
    for s in [max(0.0,a+d) for d in (-0.2,0,1.5,3) if a+d<b-2]:
     got=[w for w in get(model.transcribe(pcm[int(s*16000):int(b*16000)],**opts),s) if w['start']>=a-.2 and w['end']<=b+.2]
     if len(got)>len(extra):extra=got
     if len(extra)>=(b-s)*1.5:break
    words.extend(extra);print(f'whisper gap {a:.1f}-{b:.1f}s: +{len(extra)} words',flush=True)
   words.sort(key=lambda w:w['start'])
  finally:
   del model;gc.collect()
   if torch.cuda.is_available():torch.cuda.empty_cache()
 duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(audio)]))
 return {'text':' '.join(w['word'] for w in words),'language':language,'duration':duration,'words':words,'transcriber':'whisper-local'}
def residente(audio,language):
 """Whisper residente (contrato do inemavox/whisper_daemon.py) em EXPLICA_WHISPER_URL, padrão 127.0.0.1:7871."""
 base=os.environ.get('EXPLICA_WHISPER_URL','http://127.0.0.1:7871')
 r=requests.post(base+'/transcrever',json={'audio':str(Path(audio).resolve()),'lang':language,'words':True,
                 'prompt':CFG.get('whisper_prompt','Nei Maldaner, INEMA.')},timeout=1800)
 if r.status_code!=200:raise RuntimeError('Whisper residente HTTP '+str(r.status_code)+': '+r.text[:300])
 res=r.json();segs=res.get('segments',[])
 words=[w for s in segs for w in s.get('words',[])]
 return {'text':' '.join(w['word'] for w in words),'language':res.get('language',language),
         'duration':segs[-1]['end'] if segs else 0,'words':words,'transcriber':'residente '+res.get('motor','')}
def corrigir(d):
 """config "corrections": {"cloud": "Claude"} troca a palavra ouvida errada pelo Whisper (legenda e conferência)."""
 fix={k.lower():v for k,v in (CFG.get('corrections') or {}).items()}
 if not fix:return d
 import re
 for w in d.get('words',[]):
  m=re.match(r'^(\W*)(.*?)(\W*)$',w['word'])
  if m and m.group(2).lower() in fix:w['word']=m.group(1)+fix[m.group(2).lower()]+m.group(3)
 d['text']=' '.join(w['word'] for w in d.get('words',[]))
 return d
def chave(nome):
 for p in [Path.home()/'projetos/openpcbotv2/.env',Path.home()/'projetos/wifi/.env']:
  if not p.exists():continue
  for line in p.read_text().splitlines():
   v=line.split('=',1)[1].strip().strip('\"\'') if line.startswith(nome+'=') else ''
   if v:return v
 raise RuntimeError('Missing runtime credential: '+nome)
def gemini(audio,language,modelo):
 """Interactions API, https://ai.google.dev/gemini-api/docs/transcribe (22/12/2026): palavras em word_info, tempo em texto ("1.2s")."""
 import base64
 cfg={'mode':{'type':'verbatim','timestamp_granularities':['word']},'language_codes':[{'pt':'pt-BR','en':'en-US','es':'es-419'}.get(language,language)]}
 r=requests.post('https://generativelanguage.googleapis.com/v1beta/interactions',headers={'x-goog-api-key':chave('GEMINI_API_KEY')},timeout=1800,json={
  'model':modelo,'input':[{'type':'audio','data':base64.b64encode(audio.read_bytes()).decode(),'mime_type':'audio/mp3'}],'generation_config':{'transcription_config':cfg}})
 if r.status_code!=200:raise RuntimeError('Gemini HTTP '+str(r.status_code)+': '+r.text[:200])
 d=r.json()
 if d.get('status')!='completed':raise RuntimeError('Gemini não concluiu: '+str(d.get('status')))
 seg=lambda x:float(str(x or '0s').rstrip('s'))
 ws=[a for s in d.get('steps') or [] for c in s.get('content') or [] for a in c.get('annotations') or [] if a.get('type')=='word_info' and (a.get('text') or '').strip()]
 if any(a.get('end_offset') is None for a in ws):raise RuntimeError('Gemini devolveu palavra sem tempo')
 words=[]   # início ausente = 0 na 1ª palavra; depois, o fim da anterior
 for a in ws:words.append({'word':a['text'].strip(),'start':seg(a['start_offset']) if a.get('start_offset') else words[-1]['end'] if words else 0.0,'end':seg(a['end_offset'])})
 return {'text':' '.join(w['word'] for w in words),'language':language,'duration':words[-1]['end'] if words else 0,'words':words,'transcriber':'gemini '+modelo}
def groq(audio,language,modelo):
 secret=chave('GROQ_API_KEY')
 for attempt in range(3):
  with audio.open('rb') as f:
   r=requests.post('https://api.groq.com/openai/v1/audio/transcriptions',headers={'Authorization':'Bearer '+secret},files={'file':(audio.name,f,'audio/mpeg')},data={'model':modelo,'language':language,'response_format':'verbose_json','timestamp_granularities[]':'word'},timeout=180)
  if r.status_code==200:break
  if r.status_code not in [429,500,502,503]:raise RuntimeError('Transcription HTTP '+str(r.status_code))
  time.sleep(20)
 r.raise_for_status();return {**r.json(),'transcriber':'groq '+modelo}
def por_motor(motor,modelo,audio,language):
 d=residente(audio,language) if motor=='residente' else groq(audio,language,modelo) if motor=='groq' else gemini(audio,language,modelo) if motor=='gemini' else local(audio,language,modelo)
 d=corrigir(d);assert len(d.get('words',[]))>=CFG.get('min_words',30 if CFG.get('reel_profile') else 100),'Incomplete transcript'
 return d
def transcribe(key,language):
 dest=ROOT/'verification'/f'transcript-{key}.json'
 if dest.exists():return json.loads(dest.read_text())
 video=ROOT/'assets'/f'nei-{key}.mp4';audio=ROOT/'assets'/f'nei-{key}.mp3'
 subprocess.run(['ffmpeg','-v','error','-i',str(video),'-vn','-ar','16000','-ac','1','-b:a','64k','-y',str(audio)],check=True)
 motores=plano()
 for i,(motor,modelo) in enumerate(motores):
  try:d=por_motor(motor,modelo,audio,language);break
  except Exception as erro:
   if i+1==len(motores):
    if i==0:print(f'transcrição por {motor} falhou; sem reserva definida em INEMA_TRANSCRICAO_RESERVA',file=sys.stderr,flush=True)
    raise
   print(f'transcrição por {motor} falhou ({str(erro)[:160]}); usando a reserva definida: {motores[i+1][0]}',file=sys.stderr,flush=True)
 dest.write_text(json.dumps(d,ensure_ascii=False,indent=2));return d
if __name__=='__main__':
 d=transcribe(sys.argv[1],sys.argv[2]);print('words',len(d['words']),'duration',d.get('duration'))
