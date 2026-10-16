"""Offline fault injection: no Carb/Kit/OpenXR bindings or process launch."""
import asyncio
from enum import IntEnum
import gc
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType,SimpleNamespace
import unittest
from unittest.mock import patch
import weakref

SOURCE=Path(__file__).with_name('settings-contract-probe-v4.py')
PREFIX='/exts/llmpda.xr.participant/repair11SettingsContractProbe'

class ProbeTests(unittest.IsolatedAsyncioTestCase):
    async def exercise(self,failure=None,preexisting=False,prior_receipt=False,missing=False):
        events=[];live=weakref.WeakSet();data={PREFIX:{}} if preexisting else {};quits=[];scheduled=[];settings_access=[]
        class Item:
            def __init__(self,path,value):self.path=path;self.value=value;live.add(self);events.append(('acquire',path.rsplit('/',1)[-1]))
            def __bool__(self):return bool(self.value)
            def __del__(self):events.append(('release',self.path.rsplit('/',1)[-1]))
        def inject(boundary):
            if failure=='unknown' and boundary=='type':raise type('PrivateSecretError',(RuntimeError,),{})('SECRET-value')
            if failure==boundary:raise RuntimeError('SECRET-injected-no-payload-evidence')
        class Settings:
            def get(self,path):
                if path==PREFIX:
                    if path in data:return data[path]
                    return {} if any(key.startswith(PREFIX+'/') for key in data) else None
                if path.startswith(PREFIX+'/'):inject('read')
                value=data.get(path)
                return ({} if not value else tuple(value)) if type(value) is list else value
            def get_settings_dictionary(self,path):
                if path==PREFIX:return Item(path,{}) if self.get(path) is not None else None
                if path not in data or (missing and type(data[path]) in (dict,list)):return None
                inject('inspection');return Item(path,data[path])
            def set(self,path,value):
                inject('write')
                self_check.assertTrue(path.startswith(PREFIX+'/'));events.append(('write',path.rsplit('/',1)[-1]));data[path]=value
            def set_string_array(self,path,value):self.set(path,list(value))
            def destroy_item(self,path):
                self_check.assertEqual(path,PREFIX);events.append(('destroy',len(live)))
                self_check.assertEqual(len(live),0,'Release borrowed Items before deleting the prefix')
                for key in tuple(data):
                    if key==PREFIX or key.startswith(PREFIX+'/'):del data[key]
        class ItemType(IntEnum):BOOL=1;INT=2;FLOAT=3;STRING=4;DICTIONARY=5;COUNT=6
        class Dictionary:
            def get_item_type(self,item):
                inject('type')
                return {bool:ItemType.BOOL,int:ItemType.INT,float:ItemType.FLOAT,str:ItemType.STRING,list:ItemType.DICTIONARY,dict:ItemType.DICTIONARY}[type(item.value)]
            def get_array_length(self,item):inject('array_length');return len(item.value)
            def get_item_child_count(self,item):inject('child_count');return len(item.value)
            def is_accessible_as_array_of(self,kind,item):inject('array_access');return type(item.value) is list
        class Serializer:
            def create_string_buffer_from_dictionary(self,item):
                inject('serializer')
                if failure=='serializer_big':return 'x'*4097
                if failure=='serializer_invalid':return '{'
                return json.dumps(item.value)
        self_check=self;settings=Settings();dictionary=Dictionary();serializer=Serializer()
        app=SimpleNamespace(get_extension_manager=lambda:SimpleNamespace(is_extension_enabled=lambda _:False),post_quit=quits.append)
        context=SimpleNamespace(get_stage_id=lambda:17);viewport=SimpleNamespace(usd_context=context)
        async def next_frame(view,n_frames):
            self.assertIs(view,viewport);self.assertEqual(n_frames,2);events.append(('render',n_frames));self.assertEqual(len(live),0)
            await asyncio.sleep(0)
        context.next_frame_async=next_frame
        names=('carb','carb.settings','carb.dictionary','omni','omni.kit','omni.kit.app','omni.kit.xr','omni.kit.xr.core','omni.usd','omni.kit.viewport','omni.kit.viewport.utility')
        modules={name:ModuleType(name) for name in names}
        for name,module in modules.items():
            if '.' in name:setattr(modules[name.rsplit('.',1)[0]],name.rsplit('.',1)[1],module)
        def get_settings():settings_access.append(True);return settings
        modules['carb.settings'].get_settings=get_settings
        modules['carb.dictionary'].get_dictionary=lambda:dictionary;modules['carb.dictionary'].get_json_serializer=lambda:serializer
        modules['carb.dictionary'].ItemType=ItemType;modules['omni.kit.app'].get_app=lambda:app
        modules['omni.kit.xr.core'].XRCore=SimpleNamespace(get_singleton=lambda:SimpleNamespace(is_xr_enabled=lambda:False))
        modules['omni.usd'].get_context=lambda:context;modules['omni.kit.viewport.utility'].get_active_viewport=lambda **_:viewport
        with tempfile.TemporaryDirectory(prefix='llmpda-probe-v2-offline-') as temp,patch.dict(sys.modules,modules):
            output=Path(temp);scope={'__name__':'offline_probe_v2'};prior=b'{"prior":"unchanged"}\n'
            if prior_receipt:(output/'result.json').write_bytes(prior)
            with patch.object(asyncio,'ensure_future',side_effect=lambda coroutine:scheduled.append(coroutine)):
                exec(compile(SOURCE.read_text(encoding='utf-8'),str(SOURCE),'exec'),scope)
            scope['OUT']=output;self.assertEqual(len(scheduled),1);await scheduled.pop()
            raw=(output/'result.json').read_bytes();self.assertLessEqual(len(raw),32768);self.assertNotIn(b'SECRET',raw);receipt=json.loads(raw)
            if prior_receipt:self.assertEqual(raw,prior)
        self.assertEqual(scheduled,[]);gc.collect();self.assertEqual(len(live),0)
        return receipt,events,quits,data,settings_access

    async def test_success_releases_all_22_rows_before_destroy(self):
        receipt,events,quits,data,_=await self.exercise()
        self.assertEqual(quits,[0]);self.assertEqual(len(receipt['rows']),22)
        self.assertEqual([row['case'] for row in receipt['rows']],[f'plan_{i}' for i in range(1,18)]+['generic_empty_dict','generic_empty_array','generic_nonempty_array','typed_empty_array','typed_nonempty_array'])
        self.assertTrue(receipt['bounded_work_complete']);self.assertTrue(receipt['cleanup_absent']);self.assertTrue(receipt['fresh_render_before_quit'])
        self.assertIsNone(receipt['error_phase']);self.assertEqual(data,{})
        self.assertEqual(sum(event[0]=='acquire' for event in events),22);self.assertEqual(sum(event[0]=='release' for event in events),22)
        self.assertEqual(events[-2:],[('destroy',0),('render',2)])
        for label in [row['case'] for row in receipt['rows']]:
            self.assertLess(events.index(('acquire',label)),events.index(('release',label)))
            self.assertLess(events.index(('release',label)),events.index(('destroy',0)))

    async def test_failed_inspection_and_type_release_before_destroy(self):
        for failure in ('read','inspection','type'):
            with self.subTest(failure=failure):
                receipt,events,quits,data,_=await self.exercise(failure=failure)
                self.assertEqual(quits,[1]);self.assertEqual(receipt['error_phase'],{'read':'get','inspection':'get_item','type':'item_type'}[failure]);self.assertEqual(len(receipt['rows']),1)
                self.assertEqual(receipt['rows'][-1]['subphase'],receipt['error_phase']);self.assertFalse(receipt['rows'][-1]['complete']);self.assertEqual(receipt['error_name'],'RuntimeError')
                self.assertTrue(receipt['cleanup_absent']);self.assertTrue(receipt['fresh_render_before_quit']);self.assertEqual(data,{})
                self.assertEqual(events[-2:],[('destroy',0),('render',2)])
                if failure=='type':self.assertLess(events.index(('release','plan_1')),events.index(('destroy',0)))

    async def test_failed_array_and_serializer_release_preserve_first_failure(self):
        for failure in ('array_length','child_count','array_access','serializer'):
            with self.subTest(failure=failure):
                receipt,events,quits,data,_=await self.exercise(failure=failure)
                self.assertEqual(quits,[1]);self.assertEqual(receipt['error_phase'],'serialize' if failure=='serializer' else failure)
                self.assertEqual(len(receipt['rows']),8);self.assertEqual(receipt['rows'][-1]['subphase'],receipt['error_phase']);self.assertFalse(receipt['rows'][-1]['complete']);self.assertEqual(receipt['error_name'],'RuntimeError');self.assertTrue(receipt['cleanup_absent']);self.assertEqual(data,{})
                self.assertLess(events.index(('release','plan_8')),events.index(('destroy',0)))
                self.assertEqual(sum(event[0]=='release' for event in events),8);self.assertEqual(events[-2:],[('destroy',0),('render',2)])

    async def test_preexisting_prefix_is_untouched(self):
        receipt,events,quits,data,_=await self.exercise(preexisting=True)
        self.assertEqual(quits,[1]);self.assertEqual(receipt['error_phase'],'preconditions')
        self.assertFalse(receipt['settings_prefix_owned']);self.assertFalse(receipt['cleanup_absent']);self.assertEqual(data,{PREFIX:{}})
        self.assertFalse(any(event[0] in ('write','destroy') for event in events));self.assertEqual(receipt['rows'],[])

    async def test_prior_receipt_is_not_overwritten_or_reexecuted(self):
        receipt,events,quits,data,settings_access=await self.exercise(prior_receipt=True)
        self.assertEqual(receipt,{'prior':'unchanged'});self.assertEqual(quits,[1]);self.assertEqual(events,[]);self.assertEqual(settings_access,[]);self.assertEqual(data,{})

    async def test_missing_container_is_finite_observation_and_skips_inspection(self):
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

    async def test_partial_write_unknown_error_and_serializer_bounds_are_redacted(self):
        for failure,phase,name in [('write','write','RuntimeError'),('unknown','item_type','Other'),('serializer_big','serialize','ValueError'),('serializer_invalid','parse_shape','Other')]:
            with self.subTest(failure=failure):
                receipt,events,quits,data,_=await self.exercise(failure=failure)
                self.assertEqual(quits,[1]);self.assertEqual(receipt['error_phase'],phase);self.assertEqual(receipt['error_name'],name)
                self.assertFalse(receipt['rows'][-1]['complete']);self.assertEqual(receipt['rows'][-1]['subphase'],phase)
                self.assertTrue(receipt['cleanup_absent']);self.assertEqual(data,{})
                self.assertNotIn('PrivateSecretError',json.dumps(receipt))

if __name__=='__main__':unittest.main(verbosity=2)
