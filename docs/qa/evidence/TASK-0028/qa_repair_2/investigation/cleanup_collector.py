"""Preparation only: independent cleanup collection; no native imports/actions.

Future approved probe supplies narrow public-API hooks. This module is not a
launcher and must not be used before reviewed candidate + fresh Pre-QA.
"""
import asyncio
import inspect
import time
import traceback


class CleanupCollector:
    def __init__(self, state):
        self.state = state
        self.rows = state.setdefault('cleanup_observations', [])

    def _error(self, name, exc):
        # Preserve first runtime/source failure. Independent cleanup failures
        # remain additional failures and can never turn the verdict into PASS.
        self.state['status'] = 'FAIL'
        self.rows.append({'name': name, 'status': 'ERROR',
                          'type': type(exc).__name__, 'message': str(exc),
                          'traceback': traceback.format_exc(),
                          'monotonic': time.monotonic()})

    def read(self, name, operation, predicate=lambda value: True):
        try:
            value = operation()
            passed = predicate(value)
            # A Task is control coordination, not detached JSON evidence.
            # Keep returning it to the caller without exposing its __iter__ to
            # the probe's primitive serializer (which can advance __await__).
            observed = {'type': type(value).__name__, 'awaitable_returned': True} if inspect.isawaitable(value) else value
            self.rows.append({'name': name, 'status': 'PASS' if passed else 'FAIL',
                              'observed': observed, 'monotonic': time.monotonic()})
            if not passed:
                self.state['status'] = 'FAIL'
            return value
        except Exception as exc:
            self._error(name, exc)
            return None

    async def await_step(self, name, operation, deadline):
        try:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError('Approved native teardown deadline expired')
            awaitable = operation()
            value = await asyncio.wait_for(asyncio.shield(awaitable), remaining)
            self.rows.append({'name': name, 'status': 'EXECUTED',
                              'observed': value, 'monotonic': time.monotonic()})
            return value
        except Exception as exc:
            self._error(name, exc)
            return None

    def not_executed(self, name, reason):
        self.rows.append({'name': name, 'status': 'NOT_EXECUTED', 'reason': reason,
                          'monotonic': time.monotonic()})
        self.state['status'] = 'FAIL'


async def collect_cleanup(state, hooks):
    """Proposed hook sequence, to integrate only after next Root dispatch.

    Hooks retain their original assertions and narrow public actions. Exceptions
    are collected per operation; this is failure aggregation, not suppression.
    Source comparison must retain exact diffs with phase-specific filenames.
    """
    collector = CleanupCollector(state)
    started = time.monotonic()
    deadline = started + 30
    state['native_disable_request_monotonic'] = started
    pending = collector.read('ordinary_native_stop_request', hooks['stop'])
    collector.read('source_after_disable_request', hooks['source_after_disable'])
    if pending is not None:
        await collector.await_step('native_stop_wait', lambda: pending, deadline)
    else:
        # A missing task is not proof of inactivity; next independent getter is
        # mandatory whether stop returned None normally or raised.
        state['native_stop_task'] = 'NOT_RETURNED'

    inactive = collector.read('native_inactive_before_restore', hooks['inactive'],
                              lambda value: value is True)
    collector.read('nineteen_actual_targets_restored', hooks['settings_restored'],
                   lambda value: value['match'] is True and value['count'] == 19)
    clean = collector.read('candidate_ownership_clean', hooks['ownership_clean'],
                           lambda value: value is True)
    collector.read('source_after_native_stop', hooks['source_after_stop'])
    collector.read('frozen_disk_closure', hooks['disk_closure'],
                   lambda value: value['ok'] is True)
    collector.read('loaded_source_usdutils', hooks['loaded_source'])

    if inactive is True and clean is True:
        # Hook observes actual release BEFORE Kit destroys extension fields;
        # preserves/restores the prior thread profiler in its own finally.
        collector.read('candidate_callbacks_released', hooks['release_candidate'],
                       lambda value: value['after_count'] == 0
                       and value['singleton_released'] is True
                       and value['profiler_restored'] is True)
        await collector.await_step('stage_close', hooks['close_stage'],
                                   time.monotonic() + 30)
        collector.read('stage_actually_closed', hooks['stage_closed'],
                       lambda value: value is True)
    else:
        collector.not_executed('candidate_callbacks_released',
                              'Native inactive and ownership-clean gates unproved; no unsafe forced release')
        collector.not_executed('stage_close',
                              'Native inactive and ownership-clean gates unproved')
    # Public quit and evidence persistence are in outer independent finally.
    # Wrapper owns natural-exit30s and exact-birth owned-process observations.
    return collector.rows
