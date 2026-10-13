"""Prepare the approved finite observation revision; no native execution."""
from pathlib import Path
import difflib
OUT=Path(__file__).resolve().parent
old=(OUT/'settings-contract-probe-v2.py').read_text(encoding='utf-8')
new=old.replace("OUT=ROOT/'docs/qa/evidence/TASK-0032/research/repair_11/probe'", "OUT=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_11/probe_v3/native'")
new=new.replace("'cleanup_absent':False,'error_phase':None}", "'cleanup_absent':False,'error_phase':None,'error_name':None}")
a=new.index("            phase='write';path=PREFIX+'/'+label")
b=new.index("        phase='postconditions'",a)
new=new[:a]+'''            path=PREFIX+'/'+label
            row={'case':label,'requested_type':kind(value),'requested_length':length(value),
                'observed_type':None,'observed_length':None,'python_equal':None,
                'item_type':None,'array_length':None,'child_count':None,
                'accessible_as_string_array':None,'json_shape':'unavailable',
                'subphase':'write','complete':False}
            receipt['rows'].append(row)
            item=None
            try:
                phase=row['subphase']='write'
                owns=True;receipt['settings_prefix_owned']=True
                if typed:settings.set_string_array(path,value)
                else:settings.set(path,value)
                phase=row['subphase']='get'
                observed=settings.get(path)
                row.update(observed_type=kind(observed),observed_length=length(observed),python_equal=observed==value)
                phase=row['subphase']='get_item'
                item=settings.get_settings_dictionary(path)
                if item is None:
                    row['item_type']='MISSING'
                    row['complete']=True
                    continue
                phase=row['subphase']='item_type'
                item_type=dictionary.get_item_type(item)
                enums={getattr(carb.dictionary.ItemType,n):n for n in ('BOOL','INT','FLOAT','STRING','DICTIONARY','COUNT')}
                row['item_type']=enums.get(item_type,'OTHER')
                if item_type==carb.dictionary.ItemType.DICTIONARY:
                    phase=row['subphase']='array_length'
                    row['array_length']=min(65,dictionary.get_array_length(item))
                    phase=row['subphase']='child_count'
                    row['child_count']=min(65,dictionary.get_item_child_count(item))
                    phase=row['subphase']='array_access'
                    row['accessible_as_string_array']=dictionary.is_accessible_as_array_of(carb.dictionary.ItemType.STRING,item)
                if serializer is not None and item_type==carb.dictionary.ItemType.DICTIONARY:
                    phase=row['subphase']='serialize'
                    encoded=serializer.create_string_buffer_from_dictionary(item)
                    if type(encoded) is not str or len(encoded.encode('utf-8'))>4096:raise ValueError('serializer_bound')
                    phase=row['subphase']='parse_shape'
                    decoded=json.loads(encoded);row['json_shape']=shape(decoded)
                    del decoded,encoded
                elif item_type!=carb.dictionary.ItemType.DICTIONARY:
                    row['json_shape']='not_applicable'
                row['complete']=True
            finally:
                item=None
''' +new[b:]
new=new.replace("    except BaseException:\n        receipt['error_phase']=phase", "    except BaseException as error:\n        receipt['error_phase']=phase\n        name=type(error).__name__\n        receipt['error_name']=name if name in ('ValueError','RuntimeError','TypeError','AttributeError','TimeoutError','CancelledError') else 'Other'")
target=OUT/'settings-contract-probe-v3.py';assert not target.exists()
target.write_text(new,encoding='utf-8',newline='\n')
(OUT/'probe-v3.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='settings-contract-probe-v2.py',tofile='settings-contract-probe-v3.py')),encoding='utf-8')
oldtest=(OUT/'test_probe_v2.py').read_text(encoding='utf-8')
test=oldtest.replace("with_name('settings-contract-probe-v2.py')", "with_name('settings-contract-probe-v3.py')")
test=test.replace('prior_receipt=False):','prior_receipt=False,missing=False):')
test=test.replace("                if path not in data:return None", "                if path not in data or (missing and type(data[path]) in (dict,list)):return None")
test=test.replace("self.assertEqual(receipt['error_phase'],'read');self.assertEqual(receipt['rows'],[])", "self.assertEqual(receipt['error_phase'],{'read':'get','inspection':'get_item','type':'item_type'}[failure]);self.assertEqual(len(receipt['rows']),1)\n                self.assertEqual(receipt['rows'][-1]['subphase'],receipt['error_phase']);self.assertFalse(receipt['rows'][-1]['complete']);self.assertEqual(receipt['error_name'],'RuntimeError')")
test=test.replace("'serialize' if failure=='serializer' else 'read'", "'serialize' if failure=='serializer' else failure")
test=test.replace("self.assertEqual(len(receipt['rows']),7)", "self.assertEqual(len(receipt['rows']),8);self.assertEqual(receipt['rows'][-1]['subphase'],receipt['error_phase']);self.assertFalse(receipt['rows'][-1]['complete']);self.assertEqual(receipt['error_name'],'RuntimeError')")
insert='''    async def test_missing_container_is_finite_observation_and_skips_inspection(self):
        receipt,events,quits,data,_=await self.exercise(missing=True)
        self.assertEqual(quits,[0]);self.assertEqual(len(receipt['rows']),22)
        missing=[r for r in receipt['rows'] if r['item_type']=='MISSING']
        self.assertEqual(len(missing),6)
        for row in missing:
            self.assertTrue(row['complete']);self.assertEqual(row['subphase'],'get_item')
            self.assertIsNone(row['array_length']);self.assertIsNone(row['child_count'])
            self.assertIsNone(row['accessible_as_string_array']);self.assertEqual(row['json_shape'],'unavailable')
        self.assertTrue(receipt['cleanup_absent']);self.assertIsNone(receipt['error_name'])
        self.assertEqual(sum(e[0]=='acquire' for e in events),16)

'''
test=test.replace("if __name__=='__main__':",insert+"if __name__=='__main__':")
(OUT/'test_probe_v3.py').write_text(test,encoding='utf-8',newline='\n')
