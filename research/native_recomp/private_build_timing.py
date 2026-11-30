#!/usr/bin/env python3
"""Opt-in, redacted duration telemetry for the existing private Windows build.

It does not cache, reuse, skip, alter, or execute any game-code operation.
Compilation and linking are *one* existing CMake/MSBuild invocation and
therefore deliberately share one timer until individually measured later.
"""
from __future__ import annotations

import os
import time

# Only public, fixed identifiers, never original paths, symbols or images.
TIMED_STAGES=frozenset((
    'symbols',    'apply_psq_indexed_patch',    'apply_psq_estimate_and_gqr_v5',
    'apply_verified_elf_spans_v6',    'apply_function_root_v443',    'apply_perf_sprs_v29',
    'apply_hid_state_v18',    'apply_fpscr_v19',    'apply_l2cr_v20',
    'apply_mtmsr_resume_v74',    'verify_perf_combo_v29',    'apply_hid4_continuous_v30',
    'apply_exact_dispatch_v445',    'apply_cache_continuous_v39',    'apply_cache_trace_v44',
    'apply_dcbz_v67',    'apply_cache_order_v456',    'apply_data_cache_invalidate_v532',
    'apply_native_lowmem_v63',    'apply_syscall_pc_v26',    'apply_syscall_transfer_v461',
    'apply_bat_registers_v65',    'native_tick_labels',    'exi_tick_labels',
    'si_tick_labels',    'aram_tick_labels',    'bat_roots',
    'report_table',    'si_roots',    'translator_config',
    'translator_build',    'dol_equivalence',    'translation',
    'startup_observer',    'external_observer',    'si_dispatch_observer',
    'si_ack_observer',    'si_helper_observer',    'si_second_observer',
    'si_nested_observer',    'si_os_leaf_observer',    'handler_return_observer',
    'handler_time_observer',    'transfer_prefix_observer',    'transfer_return_observer',
    'transfer_suffix_observer',    'alarm_return_observer',    'alarm_suffix_observer',
    'callback_prefix_observer',    'callback_time_observer',    'callback_frontier_observer',
    'wireless_wrapper_observer',    'wireless_write_observer',    'combined_callback_observer',
    'handler_suffix_observer',    'handler_epilogue_observer',    'handler_dispatch_return_observer',
    'scheduler_entry_observer',    'scheduler_return_observer',    'reschedule_entry_observer',
    'reschedule_return_observer',    'rfi_context_bridge',    'native_rfi_observer',
    'second_vector_observer',    'second_dispatch_observer',    'second_ack_observer',
    'success_wireless_frontier_observer',    'external_translation_audit',    'dispatcher_epilogue_preflight',
    'report_translation_audit',    'bat_translation_audit',    'strict_runtime_loader',
    'native_config',    'native_build',    'success_wireless_observer',
    'success_suffix_observer', 'success_handler_return_observer',
    'success_rfi_observer', 'success_dispatch_observer',
    'success_ack_observer', 'success_ack_helper_observer',
    'success_ack_callback_observer', 'native_execution',
))
OUTCOMES=frozenset(('passed','failed','timeout','exception'))
MAX_ELAPSED_MS=9_000_000


def begin(stage: str) -> int | None:
    """Return a monotonic timestamp only for the explicit private opt-in."""
    if type(stage) is not str or stage not in TIMED_STAGES:
        return None
    if os.environ.get('UNDERCOVER_PRIVATE_BUILD_TIMING') != '1':
        return None
    return time.perf_counter_ns()


def finish(stage: str, started: int | None, result: str) -> None:
    """Emit one bounded record, even on an exception; no private data."""
    if started is None:
        return
    if (type(stage) is not str or stage not in TIMED_STAGES or
            type(started) is not int or type(result) is not str or
            result not in OUTCOMES):
        raise ValueError('private_timing_contract')
    elapsed_ns=time.perf_counter_ns()-started
    elapsed_ms=max(0,min(MAX_ELAPSED_MS,elapsed_ns//1_000_000))
    print(f'V426_WINDOWS_DURATION stage={stage} elapsed_ms={elapsed_ms} '
          f'outcome={result} boot_verified=0',flush=True)


def outcome(rc: int, timed_out: bool=False) -> str:
    """An exit code of 124 is not an authoritative timeout witness."""
    if type(rc) is not int or type(timed_out) is not bool:
        raise ValueError('private_timing_status')
    if timed_out:
        return 'timeout'
    return 'passed' if rc==0 else 'failed'
