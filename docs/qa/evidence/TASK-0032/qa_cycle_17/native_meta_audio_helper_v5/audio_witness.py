"""Read-only objective evidence for the original native Windows tone backend."""
import hashlib,inspect,io,math,struct,wave
from pathlib import Path
NAME='tone_1000Hz_500ms_100pct.wav'
MAX_BYTES=128*1024
WINSOUND_PATH=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/DLLs/winsound.pyd')
WINSOUND_SHA='a1f2e6f0a1bc78b674f6f780bd36224f7b243b8fd09b5a5a1732bdf5352ad02b'

def provenance(module):
    path=Path(module.__file__).resolve()
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    builtin=inspect.isbuiltin(module.PlaySound)
    identity=getattr(module.PlaySound,'__module__',None)
    if path!=WINSOUND_PATH.resolve() or digest!=WINSOUND_SHA or not builtin or identity!='winsound':
        raise ValueError('real admitted winsound builtin provenance required')
    return {'path':str(path),'sha256':digest,'PlaySound_isbuiltin':builtin,'PlaySound_module':identity,'backend_modified':False}

def decode(raw):
    if not isinstance(raw,bytes) or len(raw)>MAX_BYTES or len(raw)<44:
        raise ValueError('wave byte bound')
    if raw[:4]!=b'RIFF' or raw[8:12]!=b'WAVE' or int.from_bytes(raw[4:8],'little')+8!=len(raw):
        raise ValueError('RIFF/WAVE length')
    with wave.open(io.BytesIO(raw),'rb') as sound:
        meta={'channels':sound.getnchannels(),'sample_width':sound.getsampwidth(),'sample_rate':sound.getframerate(),'frames':sound.getnframes(),'compression':sound.getcomptype()}
        pcm=sound.readframes(22051)
    if meta!=dict(channels=1,sample_width=2,sample_rate=44100,frames=22050,compression='NONE') or len(pcm)!=44100:
        raise ValueError('exact approved PCM metadata/data length')
    if not any(value[0]!=0 for value in struct.iter_unpack('<h',pcm)):
        raise ValueError('nonzero PCM required')
    return {**meta,'data_bytes':len(pcm),'file_bytes':len(raw),'nonzero_pcm':True,'sha256':hashlib.sha256(raw).hexdigest()}

def waveform(hmi_dir,*,allow_absent=False):
    directory=Path(hmi_dir).resolve()
    if directory!=(Path.home()/'LLM_PDA_Simulator_Data/hmi').resolve():
        raise ValueError('trusted public HMI_DIR required')
    path=directory/NAME
    if not path.exists() and allow_absent:return {'exists':False,'path':str(path)}
    with path.open('rb') as stream:raw=stream.read(MAX_BYTES+1)
    return {'exists':True,'path':str(path),**decode(raw)}

def correlate(warning,plan,trial,before,after):
    cfg=plan.get('modalities',{}).get('auditory_tone',{})
    if (plan.get('condition_id')!='fixed_visual_audio' or plan.get('enabled') is not True
        or cfg.get('enabled') is not True or cfg.get('frequency_hz')!=1000.0
        or cfg.get('duration_ms')!=500 or cfg.get('intensity')!=1.0
        or warning.get('warning_plan')!=plan or warning.get('condition_id')!='fixed_visual_audio'
        or warning.get('backend_status',{}).get('auditory_tone') is not True
        or warning.get('time_s')!=3.0 or 'diagnostic_early_tor' not in trial.get('events_fired',[])
        or trial.get('logger',{}).get('tor_time_s')!=3.0):
        raise ValueError('actual TOR/plan/backend audio correlation required')
    if not after.get('exists') or not after.get('nonzero_pcm'):
        raise ValueError('validated actual waveform required')
    if before.get('exists') and before['sha256']!=after['sha256']:
        raise ValueError('preexisting waveform changed')
    return {'proof_label':'GENERATED_WAVEFORM_AND_WINDOWS_PLAYBACK_INITIATED',
            'waveform_source':'preexisting unchanged waveform replay' if before.get('exists') else 'created by original backend during this trial',
            'waveform':after,'backend_auditory_tone':True,'actual_tor_time_s':3.0,
            'not_measured':['endpoint output','acoustic signal','audibility','volume','completed500ms playback','Meta-decoded or physical-headset audio']}
