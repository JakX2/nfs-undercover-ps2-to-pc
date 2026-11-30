#!/usr/bin/env python3
"""Original-free three-way control for NWiiRecomp trace-on versus trace-output.

Run one immutable privately built executable in off, quiet, full order.
Quiet keeps NWII_TRACE_CALLS=1 but sets NWII_TRACE_ONLY=FFFFFFFF, which
filters ordinary translated function entries in the PINNED runtime before
std::cout writes. This is a future opt-in owner-only experiment, not a
claim that logging causes or fixes any original-game behavior.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Callable

from windows_full_build_v426 import command,native_scope_trace_public
from same_image_flag_compare import (
    _validated_file,_safe_scratch,_validate_flags,_digest,_exit_status,
    MAX_CONFIG,MAX_LOG,
)
from trace_calls import call_entry

QUIET_SENTINEL='FFFFFFFF'
MODES=('off','quiet','full')
ONLY_DELTAS=frozenset(('NWII_TRACE_CALLS','NWII_TRACE_ONLY',
                       'NWII_TRACE_OUT','USERPROFILE','HOME'))


@dataclass(frozen=True)
class TraceModeTrial:
    mode: str
    exit_class: str
    timed_out: bool
    trace: str
    log_bounded: bool
    call_seen: bool


@dataclass(frozen=True)
class TraceOutputControl:
    trials: tuple[TraceModeTrial,...]
    comparable: bool
    quiet_no_calls: bool
    full_calls_seen: bool


def compare_trace_output(
    exe: Path,dol: Path,config: Path,scratch: Path,base_env: dict[str,str],
    *,runner: Callable=command,deadline_seconds: int=20,
) -> TraceOutputControl:
    if (type(deadline_seconds) is not int or
            not 1<=deadline_seconds<=300 or not callable(runner)):
        raise ValueError('private_deadline')
    for path in (exe,dol,config):
        _validated_file(path)
    if (len({exe.resolve(),dol.resolve(),config.resolve()})!=3 or
            config.stat().st_size>MAX_CONFIG):
        raise ValueError('private_input_alias_or_size')
    flags=_validate_flags(base_env)  # includes rejection of NWII_TRACE_ONLY
    if flags['NWII_TRACE_CALLS']!='0':
        raise ValueError('private_trace_environment')
    _safe_scratch(scratch)
    baseline=tuple(_digest(p) for p in (exe,dol,config))
    config_bytes=config.read_bytes()
    scratch.mkdir()
    observations=[]
    for mode in MODES:
        if tuple(_digest(p) for p in (exe,dol,config))!=baseline:
            raise ValueError('private_input_modified')
        out=scratch/mode
        out.mkdir()
        scoped_config=out/'config.toml'
        scoped_config.write_bytes(config_bytes)
        if _digest(scoped_config)!=baseline[2]:
            raise ValueError('private_config_mismatch')
        env=flags.copy()
        env.update(
            NWII_TRACE_CALLS='0' if mode=='off' else '1',
            NWII_TRACE_OUT=str(out),USERPROFILE=str(out),HOME=str(out),
        )
        if mode=='quiet':
            env['NWII_TRACE_ONLY']=QUIET_SENTINEL
        if (set(env)-set(flags)-ONLY_DELTAS or
                any(env[k]!=flags[k] for k in flags.keys()-ONLY_DELTAS) or
                (env.get('NWII_TRACE_ONLY')==QUIET_SENTINEL)!=(mode=='quiet')):
            raise ValueError('private_environment_delta')
        status={}
        rc=runner([exe,dol,scoped_config],out/'private.log',
                  deadline_seconds,env=env,cwd=out,timeout_status=status)
        if type(rc) is not int or type(status.get('expired')) is not bool:
            raise ValueError('private_runner_contract')
        if tuple(_digest(p) for p in (exe,dol,config))!=baseline:
            raise ValueError('private_input_modified')
        log=out/'private.log'
        if (_digest(scoped_config)!=baseline[2] or
                not log.is_file() or log.is_symlink()):
            raise ValueError('private_launch_modified')
        bounded=log.stat().st_size<=MAX_LOG
        # Never publish call targets. Traces may be buffered or absent after
        # std::_Exit(), so "no call seen" does not prove a call was never made.
        call_seen=bool(
            bounded and any(call_entry(row) is not None
                            for row in log.read_bytes().splitlines())
        )
        trace=native_scope_trace_public(out)
        if not re.fullmatch(
                r'NATIVE_SCOPE_TRACE status=(?:absent|invalid|ok).* boot_verified=0',
                trace):
            raise ValueError('private_trace_report')
        observations.append(
            TraceModeTrial(mode,_exit_status(rc,status['expired']),
                           status['expired'],trace,bounded,call_seen))
    result=tuple(observations)
    valid=all(t.trace.startswith('NATIVE_SCOPE_TRACE status=ok ')
              and t.log_bounded and not t.timed_out for t in result)
    quiet_no_calls=not result[1].call_seen and result[1].log_bounded
    full_calls_seen=result[2].call_seen
    return TraceOutputControl(
        result,bool(valid and quiet_no_calls and full_calls_seen),
        quiet_no_calls,full_calls_seen,
    )


def public_summary(out: TraceOutputControl) -> tuple[str,...]:
    if (type(out) is not TraceOutputControl or
            tuple(x.mode for x in out.trials)!=MODES or
            any(type(x) is not TraceModeTrial for x in out.trials)):
        raise ValueError('private_control_contract')
    header=(
        'NATIVE_TRACE_ONLY_CONTROL same_image=1 same_dol=1 same_config=1 '
        'fixed_timeout=1 modes=off_quiet_full comparable='+str(int(out.comparable))+
        ' quiet_no_calls='+str(int(out.quiet_no_calls))+
        ' full_calls_seen='+str(int(out.full_calls_seen))+
        ' causal_proof=0 boot_verified=0'
    )
    lines=[]
    for trial in out.trials:
        if (trial.exit_class not in ('zero','nonzero','exception','timeout') or
                not trial.trace.startswith('NATIVE_SCOPE_TRACE status=')):
            raise ValueError('private_control_contract')
        lines.append('NATIVE_TRACE_ONLY_TRIAL mode='+trial.mode+
                     ' exit='+trial.exit_class+
                     ' log_bounded='+str(int(trial.log_bounded))+
                     ' call_seen='+str(int(trial.call_seen))+
                     ' '+trial.trace)
    return (header,*lines)
