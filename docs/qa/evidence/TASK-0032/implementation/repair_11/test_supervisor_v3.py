"""Offline supervisor regressions: no OS query, native process or Kit execution."""
import json
import unittest
from unittest.mock import patch
import supervisor_v3 as s

ROOT=s.Identity(101,100,'639271017000000000','root.exe')
CHILD=s.Identity(102,101,'639271017000000001','child.exe')

class Proc:
    pid=101
    def __init__(self):self.running=True;self.killed=False;self.exit=0
    def poll(self):return None if self.running else self.exit
    def kill(self):self.killed=True;self.running=False;self.exit=-1
    def wait(self,timeout):assert not self.running;return self.exit

class Tests(unittest.TestCase):
    def test_singleton_array_empty_and_lossless_creation_identity(self):
        row=s.asdict(ROOT)
        self.assertEqual(s.normalize(json.dumps(row)),[ROOT])
        self.assertEqual(s.normalize(json.dumps([row,s.asdict(CHILD)])),[ROOT,CHILD])
        self.assertEqual(s.normalize(''),[]);self.assertEqual(s.normalize('[]'),[])
        self.assertFalse(s.is_same(ROOT,s.Identity(101,100,'639271017000000001','root.exe')))
        self.assertTrue(s.eligible_child(CHILD,{101:ROOT}))
        self.assertFalse(s.eligible_child(s.Identity(102,101,'639271016999999999','child.exe'),{101:ROOT}))

    def test_malformed_identity_never_coerces_datetime_or_pid(self):
        for change in ({'creation_ticks':'2026-10-09T00:14:12Z'},{'creation_ticks':639271017000000000},{'pid':True},{'exe':None}):
            with self.subTest(change=change),self.assertRaises(ValueError):s.normalize(json.dumps(s.asdict(ROOT)|change))

    def run_monitor(self,mode):
        proc=Proc();owned={101:ROOT};hashes={101:'root-hash'};records={};stops=[];child_alive=True
        def query(field,pids):
            nonlocal child_alive
            if mode=='cleanup_query_error' and not proc.running:raise RuntimeError('private-query')
            if field=='ParentProcessId':
                if mode=='query_error':raise RuntimeError('private-error')
                return [CHILD]
            result=[]
            if 101 in pids and proc.running:result.append(ROOT)
            if 102 in pids and child_alive:
                result.append(s.Identity(102,101,'639271017000000002','child.exe') if mode=='reuse' and not proc.running else CHILD)
            return result
        def stop(row,digest):
            nonlocal child_alive
            if mode=='cleanup_stop_error':raise RuntimeError('private-stop')
            self.assertEqual(row,CHILD);self.assertEqual(digest,'child-hash');stops.append(row.pid);child_alive=False
        def sleep(_):
            if mode!='timeout':proc.running=False;proc.exit=7
        ticks=iter([0,0,3,3])
        with patch.object(s,'sha',return_value='child-hash'):
            outcome=s.monitor(proc,owned,hashes,2,lambda n,v:records.setdefault(n,v),query,stop,lambda:next(ticks),sleep)
        return proc,outcome,stops,records

    def test_natural_exit_keeps_direct_exit_and_cleans_retained_child(self):
        proc,result,stops,records=self.run_monitor('natural')
        self.assertFalse(proc.killed);self.assertEqual(result['actual_exit_code'],7)
        self.assertTrue(result['natural_exit']);self.assertEqual(records['root-exit.json'],dict(actual_exit_code=7,natural_exit=True))
        self.assertEqual(stops,[102]);self.assertEqual(result['remaining_owned'],[])
        self.assertEqual(records['child-102.json']['identity']['creation_ticks'],CHILD.creation_ticks)

    def test_reused_child_pid_is_never_killed(self):
        proc,result,stops,_=self.run_monitor('reuse')
        self.assertEqual(stops,[]);self.assertEqual(result['cleanup'][0]['action'],'identity_changed_not_touched')

    def test_timeout_kills_only_owned_root_and_child(self):
        proc,result,stops,_=self.run_monitor('timeout')
        self.assertTrue(proc.killed);self.assertTrue(result['timed_out']);self.assertEqual(stops,[102]);self.assertEqual(result['actual_exit_code'],-1)
        self.assertFalse(result['natural_exit'])

    def test_query_failure_still_retains_direct_root_exit_receipt(self):
        proc,result,stops,_=self.run_monitor('query_error')
        self.assertTrue(proc.killed);self.assertEqual(result['actual_exit_code'],-1)
        self.assertEqual(result['supervisor_error'],'RuntimeError');self.assertEqual(stops,[])

    def test_cleanup_query_failure_preserves_actual_root_exit_and_unknown_remaining(self):
        proc,result,stops,records=self.run_monitor('cleanup_query_error')
        self.assertEqual(records['root-exit.json'],dict(actual_exit_code=7,natural_exit=True))
        self.assertIsNone(result['remaining_owned']);self.assertEqual(len(result['cleanup_errors']),2)
        self.assertEqual(records['process-outcome.json']['actual_exit_code'],7)

    def test_cleanup_stop_failure_preserves_root_exit_and_live_child_receipt(self):
        proc,result,stops,records=self.run_monitor('cleanup_stop_error')
        self.assertEqual(records['root-exit.json'],dict(actual_exit_code=7,natural_exit=True))
        self.assertEqual(result['remaining_owned'],[s.asdict(CHILD)])
        self.assertEqual(result['cleanup_errors'],[dict(pid=102,error_name='RuntimeError')])

if __name__=='__main__':unittest.main(verbosity=2)
