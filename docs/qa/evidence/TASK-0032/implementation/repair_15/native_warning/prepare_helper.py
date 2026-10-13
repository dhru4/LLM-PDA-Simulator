import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7]
OLD=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_13/browser_helper_v3'
OUT=Path(__file__).resolve().parent.parent/'native_warning_helper'
OUT.mkdir(exist_ok=False)
original={name:(OLD/name).read_bytes() for name in ('observation.py','native_observer.py','test_observation.py','recipe.json')}
text=original['observation.py'].decode()
head,body=text.split('class Observation:',1)
body=body.replace('self.failed=False','self.failed=False;self.first_failure=None',1)
marker='    def measured(self,began):'
method='''    def fail(self,operation,error=None):
        self.failed=True
        if self.first_failure is not None:return
        operations={'tick','sample','archive','flush','finish'}
        names={'ValueError','TypeError','RuntimeError','OSError','PermissionError','FileNotFoundError','CancelledError','AssertionError'}
        name=type(error).__name__ if error is not None else 'BoundExceeded'
        self.first_failure={'operation':operation if operation in operations else 'OTHER',
                            'exception_name':name if name in names or name=='BoundExceeded' else 'OTHER',
                            'utc':time.time()}

'''
body=body.replace(marker,method+marker)
body=body.replace('except BaseException:self.failed=True;self.profile.stop()',"except BaseException as error:self.fail('tick',error);self.profile.stop()")
body=body.replace('self.failed=True;self.sample_overflow=True;return',"self.fail('sample');self.sample_overflow=True;return")
body=body.replace('except (ValueError,TypeError):self.failed=True',"except (ValueError,TypeError) as error:self.fail('sample',error)")
body=body.replace('if len(self.paths)>=16:self.failed=True;continue',"if len(self.paths)>=16:self.fail('archive');continue")
body=body.replace('failed=self.failed)',"failed=self.failed,first_failure=None if self.first_failure is None else dict(self.first_failure))")
body=body.replace('except BaseException:self.failed=True',"except BaseException as error:self.fail('flush',error)",1)
body=body.replace('except BaseException:self.failed=True',"except BaseException as error:self.fail('finish',error)")
body=body.replace("failed=payload['failed'])","failed=payload['failed'],first_failure=payload['first_failure'])")
(OUT/'observation.py').write_text(head+'class Observation:'+body,encoding='utf-8',newline='\n')
text=original['native_observer.py'].decode()
text=text.replace('get_media_status,get_media_diagnostics,get_media_failure_details','get_media_status,get_media_diagnostics,get_media_failure_details,get_warning_view_status')
text=text.replace("'failure_details':get_media_failure_details(),","'failure_details':get_media_failure_details(),'warning_view':get_warning_view_status(),")
text=text.replace("window=omni.ui.Workspace.get_window('LLM-PDA Participant Warning')","window=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');visual=service.visual_presentation()")
text=text.replace("'warning_visible':window is not None and window.visible,","'warning_visible':window is not None and window.visible,'warning_source_visible':visual['visible'] if type(visual) is dict and type(visual.get('visible')) is bool else None,")
(OUT/'native_observer.py').write_text(text,encoding='utf-8',newline='\n')
text=original['test_observation.py'].decode()
test='''
class FailureMetadataTests(unittest.IsolatedAsyncioTestCase):
    async def test_first_failure_metadata_is_finite_copied_and_preserves_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            observer=Observation(folder,{})
            observer.sample({'private':object()},time.perf_counter())
            first=dict(observer.first_failure)
            self.assertEqual(set(first),{'operation','exception_name','utc'})
            self.assertEqual(first['operation'],'sample');self.assertEqual(first['exception_name'],'ValueError')
            self.assertIs(type(first['utc']),float)
            observer.fail('finish',OSError('SECRET /private/path payload'))
            self.assertEqual(observer.first_failure,first)
            payload=observer.payload();payload['first_failure']['operation']='foreign'
            self.assertEqual(observer.first_failure,first)
            self.assertFalse(await observer.finish())
            saved=json.loads((Path(folder)/'observer_quality.json').read_text())
            self.assertTrue(saved['failed']);self.assertEqual(saved['first_failure'],first)
            self.assertNotIn('SECRET',json.dumps(saved));self.assertNotIn('private',json.dumps(saved))

'''
text=text.replace("if __name__=='__main__':",test+"if __name__=='__main__':")
(OUT/'test_observation.py').write_text(text,encoding='utf-8',newline='\n')
(OUT/'provenance.json').write_text(json.dumps({'original_directory':str(OLD),'files':{name:hashlib.sha256(data).hexdigest() for name,data in original.items()},'production_changed':False,'native_executed':False},indent=2),encoding='utf-8')
