"""Two necessary state-specific trials, gated by the exact completed re-entry boundary."""
import copy

class PhaseGuard:
    def __init__(self):
        self.phase='running_exit';self.baseline=None;self.journal_sha=None

    def check_trial(self,count):
        if type(count) is not int or count<0 or count>(2 if self.phase=='completion' else 1):
            raise AssertionError('trial_phase_limit')

    def unlock_second(self,trials,aborted,stopped,accepted_aborts):
        if self.phase!='running_exit' or trials!=1 or aborted is not True or stopped is not True or accepted_aborts!=1:
            raise AssertionError('durable_running_exit_required')
        self.phase='completion'

    def seal(self,state,journal_sha,trials,complete,stopped):
        if self.phase!='completion' or self.baseline is not None or trials!=2 or complete is not True or stopped is not True:
            raise AssertionError('completed_boundary_required')
        if type(journal_sha) is not str or len(journal_sha)!=64:raise AssertionError('journal_digest_required')
        self.baseline=copy.deepcopy(state);self.journal_sha=journal_sha
        self.phase='complete_reentry'

    def compare(self,state,journal_sha,trials,stopped):
        if self.baseline is None or state!=self.baseline or journal_sha!=self.journal_sha or trials!=2 or stopped is not True:
            raise AssertionError('reentry_boundary_mutated')

    def unlock(self,state,journal_sha,trials,stopped):
        if self.phase!='complete_reentry':raise AssertionError('complete_reentry_required')
        self.compare(state,journal_sha,trials,stopped);self.phase='loss'
