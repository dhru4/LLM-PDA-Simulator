"""Offline bounded UNKNOWN metadata regressions; no process launch or OS query."""
import json
import unittest
from unittest.mock import patch
import supervisor_v4 as s

ROOT=s.Identity(101,100,'639271017000000000','root.exe')
CHILD=s.Identity(102,101,'639271017000000001','child.exe')

class Proc:
    pid=101
    def __init__(self):self.running=True;self.killed=False;self.exit=0
    def poll(self):return None if self.running else self.exit
    def kill(self):self.killed=True;self.running=False;self.exit=-1
    def wait(self,timeout):assert not self.running;return self.exit

class Tests(unittest.TestCase):
    def test_singleton_array_empty_and_exact_ticks(self):
        inv=s.Inventory()
        self.assertEqual(s.normalize(json.dumps(s.asdict(ROOT)),'root',inv).rows,[ROOT])
        self.assertEqual(s.normalize(json.dumps([s.asdict(ROOT)]),'root',inv).rows,[ROOT])
        self.assertEqual(s.normalize('','root',inv).rows,[]);self.assertTrue(inv.complete)
        self.assertFalse(s.is_same(ROOT,s.Identity(101,100,'639271017000000001','root.exe')))

    def test_mixed_valid_and_unknown_records_keep_valid_and_latch_incomplete(self):
        inv=s.Inventory();bad=s.asdict(CHILD)|{'exe':None}
        observed=s.normalize(json.dumps([s.asdict(ROOT),bad]),'discovery',inv)
        self.assertEqual(observed.rows,[ROOT]);self.assertFalse(observed.complete);self.assertFalse(inv.complete)
        self.assertEqual(inv.events,[dict(role='discovery',reason='exe',pid=102,creation_present=True,creation_valid=True,exe_present=False)])
        s.normalize('[]','final',inv);self.assertFalse(inv.complete)

    def test_reason_roles_redaction_bounds_and_saturation(self):
        inv=s.Inventory()
        for reason,change in [('schema',{'secret':'SECRET'}),('pid',{'pid':True}),('creation',{'creation_ticks':'SECRET'}),('exe',{'exe':None})]:
            result=s.normalize(json.dumps(s.asdict(ROOT)|change),'owned',inv)
            self.assertFalse(result.complete);self.assertEqual(inv.events[-1]['reason'],reason)
        s.normalize('{SECRET','cleanup',inv);self.assertEqual(inv.events[-1]['reason'],'json')
        s.normalize('x'*65537,'discovery',inv);self.assertEqual(inv.events[-1]['reason'],'bound')
        for _ in range(66000):inv.gap('owned','query')
        raw=json.dumps(inv.snapshot()).encode('utf-8')
        self.assertLessEqual(len(raw),4096);self.assertNotIn(b'SECRET',raw)
        self.assertEqual(inv.count,65535);self.assertEqual(len(inv.events),16)

    def test_public_query_failure_becomes_unknown_without_exception_payload(self):
        inv=s.Inventory()
        with patch.object(s,'powershell',side_effect=RuntimeError('SECRET')):
            result=s.query('ProcessId',[101],'root',inv)
        self.assertEqual(result.rows,[]);self.assertFalse(result.complete)
        self.assertEqual(inv.events[0]['reason'],'query');self.assertNotIn('SECRET',json.dumps(inv.snapshot()))

    def run_monitor(self,mode):
        proc=Proc();owned={101:ROOT};hashes={101:'root-hash'};records={};stops=[];child_alive=True;inv=s.Inventory()
        def query(field,pids,role,inventory):
            nonlocal child_alive
            if mode=='query_gap' and proc.running:
                inventory.gap(role,'query');return s.Observation([],False)
            if mode=='cleanup_query_gap' and not proc.running:
                inventory.gap(role,'query');return s.Observation([],False)
            if field=='ParentProcessId':
                if mode=='mixed':
                    inventory.gap(role,'exe',{'pid':999,'creation_ticks':CHILD.creation_ticks,'exe':None})
                    return s.Observation([CHILD],False)
                return s.Observation([CHILD],True)
            result=[]
            if 101 in pids and proc.running:result.append(ROOT)
            if 102 in pids and child_alive:
                result.append(s.Identity(102,101,'639271017000000002','child.exe') if mode=='reuse' and not proc.running else CHILD)
            return s.Observation(result,True)
        def stop(row,digest):
            nonlocal child_alive
            if mode=='cleanup_stop_error':raise RuntimeError('SECRET')
            self.assertEqual(row,CHILD);self.assertEqual(digest,'child-hash');stops.append(row.pid);child_alive=False
        def sleep(_):
            if mode!='timeout':proc.running=False;proc.exit=7
        ticks=iter([0,0,3,3])
        with patch.object(s,'sha',side_effect=PermissionError('SECRET') if mode=='hash_gap' else None,return_value='child-hash'):
            result=s.monitor(proc,owned,hashes,2,lambda n,v:records.setdefault(n,v),inv,query,stop,lambda:next(ticks),sleep)
        return proc,result,stops,records,owned

    def test_metadata_query_gap_does_not_kill_direct_root(self):
        proc,result,stops,records,owned=self.run_monitor('query_gap')
        self.assertFalse(proc.killed);self.assertTrue(result['natural_exit']);self.assertEqual(result['actual_exit_code'],7)
        self.assertFalse(result['inventory']['inventory_complete']);self.assertEqual(list(owned),[101])
        self.assertEqual(records['root-exit.json'],dict(actual_exit_code=7,natural_exit=True))

    def test_mixed_unknown_discovery_never_owns_unknown_but_cleans_valid_child(self):
        proc,result,stops,_,owned=self.run_monitor('mixed')
        self.assertFalse(proc.killed);self.assertEqual(stops,[102]);self.assertNotIn(999,owned)
        self.assertFalse(result['inventory']['inventory_complete']);self.assertEqual(result['remaining_owned'],[])

    def test_disappearing_executable_hash_is_unknown_and_does_not_kill_root(self):
        proc,result,stops,_,owned=self.run_monitor('hash_gap')
        self.assertFalse(proc.killed);self.assertEqual(stops,[]);self.assertNotIn(102,owned)
        self.assertEqual(result['inventory']['events'][0]['reason'],'hash')

    def test_natural_exit_and_strict_child_cleanup(self):
        proc,result,stops,records,_=self.run_monitor('natural')
        self.assertTrue(result['natural_exit']);self.assertEqual(stops,[102]);self.assertTrue(result['inventory']['inventory_complete'])
        self.assertEqual(records['root-exit.json']['actual_exit_code'],7)

    def test_timeout_is_original_deadline_and_direct_root_termination(self):
        proc,result,stops,_,_=self.run_monitor('timeout')
        self.assertTrue(result['timed_out']);self.assertFalse(result['natural_exit']);self.assertTrue(proc.killed);self.assertEqual(stops,[102])

    def test_reused_child_is_not_terminated(self):
        _,result,stops,_,_=self.run_monitor('reuse')
        self.assertEqual(stops,[]);self.assertEqual(result['cleanup'][0]['action'],'identity_changed_not_touched')

    def test_unknown_final_inventory_never_claims_zero(self):
        _,result,stops,records,_=self.run_monitor('cleanup_query_gap')
        self.assertIsNone(result['remaining_owned']);self.assertEqual(stops,[])
        self.assertEqual(result['cleanup'][0]['action'],'unknown_not_touched')
        self.assertEqual(records['root-exit.json']['actual_exit_code'],7)

    def test_cleanup_error_preserves_root_exit_and_safe_partial_receipt(self):
        _,result,stops,records,_=self.run_monitor('cleanup_stop_error')
        self.assertEqual(result['remaining_owned'],[s.asdict(CHILD)])
        self.assertEqual(records['root-exit.json']['actual_exit_code'],7)
        self.assertNotIn('SECRET',json.dumps(result));self.assertFalse(result['inventory']['inventory_complete'])

if __name__=='__main__':unittest.main(verbosity=2)
