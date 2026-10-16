import copy,io,struct,unittest,wave,winsound
from types import SimpleNamespace
from audio_witness import decode,provenance,correlate,waveform,MAX_BYTES

def wav(*,channels=1,width=2,rate=44100,frames=22050,nonzero=True):
    buf=io.BytesIO()
    with wave.open(buf,'wb') as f:
        f.setnchannels(channels);f.setsampwidth(width);f.setframerate(rate)
        f.writeframes((b'\x01' if nonzero else b'\x00')*(frames*channels*width))
    return buf.getvalue()

class AudioWitness(unittest.TestCase):
    def test_valid_exact_waveform(self):
        value=decode(wav());self.assertEqual(value['frames'],22050);self.assertEqual(value['data_bytes'],44100);self.assertTrue(value['nonzero_pcm'])
    def test_invalid_waveforms(self):
        for raw in [b'x',b'x'*(MAX_BYTES+1),wav(nonzero=False),wav(channels=2),wav(width=1),wav(rate=22050),wav(frames=22049),wav()[:-1],wav()+b'extra']:
            with self.assertRaises((ValueError,wave.Error)):decode(raw)
    def test_real_builtin_provenance(self):
        actual=provenance(winsound);self.assertTrue(actual['PlaySound_isbuiltin']);self.assertEqual(actual['PlaySound_module'],'winsound')
        with self.assertRaises(ValueError):provenance(SimpleNamespace(__file__=winsound.__file__,PlaySound=lambda *_:None))
    def test_untrusted_directory(self):
        with self.assertRaises(ValueError):waveform('D:/not-controlled-hmi',allow_absent=True)
    def sample(self):
        plan={'condition_id':'fixed_visual_audio','enabled':True,'modalities':{'auditory_tone':{'enabled':True,'frequency_hz':1000.0,'duration_ms':500,'intensity':1.0}}}
        warning={'condition_id':'fixed_visual_audio','warning_plan':copy.deepcopy(plan),'backend_status':{'auditory_tone':True},'time_s':3.0}
        trial={'events_fired':['diagnostic_early_tor'],'logger':{'tor_time_s':3.0}}
        after={'exists':True,**decode(wav())};return plan,warning,trial,after
    def test_existing_and_created_truth(self):
        p,w,t,a=self.sample();self.assertIn('preexisting',correlate(w,p,t,a,a)['waveform_source'])
        self.assertIn('created',correlate(w,p,t,{'exists':False},a)['waveform_source'])
        self.assertEqual(correlate(w,p,t,a,a)['proof_label'],'GENERATED_WAVEFORM_AND_WINDOWS_PLAYBACK_INITIATED')
    def test_actual_correlation_rejects_intention_only(self):
        for bad in (False,1,None):
            p,w,t,a=self.sample();w['backend_status']['auditory_tone']=bad
            with self.assertRaises(ValueError):correlate(w,p,t,a,a)
        p,w,t,a=self.sample();w['time_s']=4
        with self.assertRaises(ValueError):correlate(w,p,t,a,a)
        p,w,t,a=self.sample();t['events_fired']=[]
        with self.assertRaises(ValueError):correlate(w,p,t,a,a)
        p,w,t,a=self.sample();p['modalities']['auditory_tone']['frequency_hz']=500
        with self.assertRaises(ValueError):correlate(w,p,t,a,a)
        p,w,t,a=self.sample()
        with self.assertRaises(ValueError):correlate(w,p,t,{**a,'sha256':'changed'},a)

if __name__=='__main__':unittest.main(verbosity=2)
