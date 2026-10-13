"""Exact ABORT prerequisite then one current-generation confirmation; no extra phases."""
class PhaseGuard:
 def __init__(self):self.phase='running_exit'
 def check_trial(self,count):
  if type(count) is not int or count<0 or count>(2 if self.phase in ('confirmation','confirmed') else 1):raise AssertionError('trial_phase_limit')
 def unlock_second(self,trials,aborted,stopped,accepted_aborts):
  if self.phase!='running_exit' or type(trials) is not int or trials!=1 or aborted is not True or stopped is not True or type(accepted_aborts) is not int or accepted_aborts!=1:raise AssertionError('durable_running_exit_required')
  self.phase='confirmation'
 def confirm(self,trials,starts,aborts,trial_state):
  if self.phase!='confirmation' or type(trials) is not int or trials!=2 or type(starts) is not int or starts!=2 or type(aborts) is not int or aborts!=1 or trial_state not in ('RUNNING','COMPLETE'):raise AssertionError('exact_second_START_required')
  self.phase='confirmed'
