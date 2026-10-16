"""One genuine COMPLETE prerequisite; independent zero-trial loss is never re-entry proof."""
import copy

class PhaseGuard:
    def __init__(self):
        self.phase='completion';self.baseline=None;self.journal_sha=None;self.loss_used=False

    def check_trial(self,count):
        if type(count) is not int or count<0 or count>1 or self.phase!='completion':
            raise AssertionError('trial_phase_limit')

    def _bind(self,state,journal_sha):
        if type(journal_sha) is not str or len(journal_sha)!=64 or any(c not in '0123456789abcdef' for c in journal_sha):
            raise AssertionError('journal_digest_required')
        self.baseline=copy.deepcopy(state);self.journal_sha=journal_sha

    def seal(self,state,journal_sha,trials,complete,stopped,starts,aborts):
        if self.phase!='completion' or self.baseline is not None or type(trials) is not int or trials!=1 or complete is not True or stopped is not True or type(starts) is not int or starts!=1 or type(aborts) is not int or aborts!=0:
            raise AssertionError('completed_boundary_required')
        self._bind(state,journal_sha);self.phase='complete_reentry'

    def compare(self,state,journal_sha,trials,stopped):
        expected=0 if self.phase=='fallback_loss' else 1
        if self.baseline is None or state!=self.baseline or journal_sha!=self.journal_sha or type(trials) is not int or trials!=expected or stopped is not True:
            raise AssertionError('boundary_mutated')

    def unlock(self,state,journal_sha,trials,stopped):
        if self.phase!='complete_reentry':raise AssertionError('complete_reentry_required')
        self.compare(state,journal_sha,trials,stopped);self.phase='loss'

    def fallback(self,state,journal_sha,trials,stopped,starts,trial_idle,healthy):
        if self.phase!='completion' or self.baseline is not None or type(trials) is not int or trials!=0 or type(starts) is not int or starts!=0 or stopped is not True or trial_idle is not True or healthy is not True:
            raise AssertionError('independent_zero_trial_loss_required')
        self._bind(state,journal_sha);self.phase='fallback_loss'

    def take_loss(self,state,journal_sha,trials,stopped,healthy):
        if self.phase not in ('loss','fallback_loss') or self.loss_used or healthy is not True:
            raise AssertionError('one_healthy_stopped_loss_required')
        self.compare(state,journal_sha,trials,stopped);self.loss_used=True
