"""Bounded existing evidence writer, with no repeated timing/profile experiment."""
from observation import Observation
class ResidualObservation(Observation):
    def tick(self):
        try:self.flush()
        except BaseException as error:self.fail('tick',error)
    async def finish(self):
        # No monitor was armed. Preserve actual writer errors, overflow and count equality.
        if self.task is not None:
            try:await self.task
            except BaseException as error:self.fail('finish',error)
            self.task=None
        self.flush(force=True,final=True)
        if self.task is not None:
            try:await self.task
            except BaseException as error:self.fail('finish',error)
            self.task=None
        return not self.failed and not self.sample_overflow and self.sample_count==self.written_samples and self.sample_count>0 and not self.profile.armed
