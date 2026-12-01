#!/usr/bin/env python3
"""Private native Windows x64 link/start lane with an original-free control."""
from __future__ import annotations
import argparse
import hashlib
import os
import re
from pathlib import Path
import struct
import subprocess
import sys
from windows_startup_scope_v434 import SCOPES,contract,audit,launch_flags,requires_exi_profile,requires_si_profile,requires_sram_profile,requires_sc_overlay,requires_external_overlay,REPORT_SCOPES,EXTERNAL_SCOPES
from write_exi_profile_v505 import encode as encode_exi_profile,create as create_exi_profile
from write_sram_profile_v536 import sram_fixture,wireless_zero_fixture
from windows_time_suffix_v750 import launch_overlay, inspect as inspect_suffix
from windows_transfer_prefix_v751 import plan as make_transfer_plan, inspect as inspect_transfer
from windows_transfer_return_v752 import inspect as inspect_transfer_return
from windows_transfer_suffix_v753 import inspect as inspect_transfer_suffix
from windows_alarm_return_v754 import inspect as inspect_alarm_return
from windows_alarm_suffix_v755 import inspect as inspect_alarm_suffix
from windows_callback_prefix_v756 import inspect as inspect_callback_prefix
from windows_callback_time_v758 import inspect as inspect_callback_time
from windows_callback_frontier_v759 import inspect as inspect_callback_frontier
from windows_wireless_wrapper_v760 import inspect as inspect_wireless_wrapper
from windows_wireless_write_v761 import inspect as inspect_wireless_write
from windows_combined_callback_v762 import inspect_completed as inspect_combined_callback
from windows_handler_return_v763 import inspect as inspect_handler_return
from windows_native_rfi_v926 import inspect as inspect_native_rfi
from windows_second_vector_v949 import inspect as inspect_second_vector
from windows_second_dispatch_v954 import inspect as inspect_second_dispatch
from windows_second_ack_v960 import inspect as inspect_second_ack
from windows_post_ack_v970 import inspect as inspect_post_ack
from windows_shared_completion_v993 import inspect as inspect_shared_post_ack
from windows_second_time_v975 import inspect as inspect_second_time
from windows_second_frontier_v981 import inspect as inspect_second_frontier
from windows_success_frontier_v995 import inspect as inspect_success_frontier
from windows_transfer_abi_v1040 import inspect as inspect_transfer_abi, inspect_success as inspect_success_transfer_abi
from windows_success_third_v1400 import inspect as inspect_success_third
from windows_success_alarm_v1401 import inspect as inspect_success_alarm
from windows_success_callback_v1402 import inspect as inspect_success_callback
from windows_success_time_v1403 import inspect as inspect_success_time
from windows_success_wireless_frontier_v1420 import inspect as inspect_success_wireless_frontier
from windows_success_wireless_return_v1421 import inspect as inspect_success_wireless
from windows_success_suffix_v1422 import inspect as inspect_success_suffix
from windows_success_handler_return_v1430 import inspect as inspect_success_handler_return
from windows_success_rfi_v1440 import inspect as inspect_success_rfi
from windows_success_dispatch_v1450 import inspect as inspect_success_dispatch
from windows_success_ack_v1460 import inspect as inspect_success_ack
from windows_success_ack_helper_v1461 import inspect as inspect_success_ack_helper
from windows_success_ack_callback_v1462 import inspect as inspect_success_ack_callback
from windows_progression_matrix_v757 import run as run_progression, run_native_rfi as run_post_rfi, ProgressionFailure, full_image_environment, stage_environment, STAGES
from private_build_timing import begin as private_timing_begin, finish as private_timing_finish, outcome as private_timing_outcome

HOST=Path(__file__).resolve().parent
PIN='595f176f1d24cc54ff2e8389feed12d7fb553cc2'
OWNER_SHA='16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4'
ENTRY=0x80004000
NEXT=ENTRY+32
DATA=0x80001000
SWAP='__builtin_bswap32('
SWAP_NEW='CPUContext::portable_bswap32('
CTX='  CPUContext() : gpr{0}, fpr{0.0}, ps1{0.0}, cr{}, pc(0), lr(0), ctr(0), xer(0), '
CTX_NEW='''  static constexpr uint32_t portable_bswap32(uint32_t v) noexcept {
    return ((v & 0xffu) << 24) | ((v & 0xff00u) << 8) |
           ((v >> 8) & 0xff00u) | (v >> 24);
  }
'''+CTX
MAIN='int main(int argc, char **argv) {'
MAIN_NEW=MAIN+'''\n#ifdef _WIN32
  SDL_SetMainReady();
#endif'''
CMAKE='target_link_libraries(UndercoverWiiLocal PRIVATE nwiiruntime)'
CMAKE_NEW=CMAKE+'''\nif(WIN32)
    target_compile_definitions(UndercoverWiiLocal PRIVATE SDL_MAIN_HANDLED NOMINMAX)
    target_compile_definitions(nwiiruntime PRIVATE NOMINMAX)
endif()
'''
TRACE='void trace_call(uint32_t func_addr, CPUContext &ctx) {'
INTERPRETER=('void interpret_step(CPUContext& ctx) {','void micro_interpret(CPUContext& ctx, uint32_t opcode, uint32_t pc) {')
# The SHA-pinned emitter can compile PPC bl into a direct C++ call.
# Witness the recompiled target's *function entry*, not dispatch(target).
SYNTH_FUNCTION_ANCHOR=(
    '    if (nwii::runtime::g_trace_calls && ctx.pc == 0x80004020) '
    'nwii::runtime::trace_call(0x80004020, ctx);')
SYNTH_FUNCTION=SYNTH_FUNCTION_ANCHOR+'''
    // Original-free translated PPC branch target; checked regardless of
    // whether native call-log instrumentation is enabled.
    if (std::getenv("UNDERCOVER_V426_SYNTHETIC") && ctx.pc == 0x80004020u) {
        const bool ok = ctx.lr == 0x8000401cu &&
            ctx.gpr[6] == 0x12345678u &&
            ctx.mmu.read32(0x80001000u) == 0x78563412u;
        std::cout << "V426_SYNTHETIC_SWAP verified=" << unsigned(ok) << std::endl;
        std::_Exit(ok ? 0 : 82);
    }'''

class BuildError(Exception):
    pass

def native_scope_trace_public(launch:Path)->str:
    """Only numeric trace metadata is allowed out of owner-private scratch."""
    path=launch/'native_trace.private.txt'
    prefix='NATIVE_SCOPE_TRACE '
    if not path.is_file() or path.is_symlink() or path.stat().st_size>256*1024:
        return prefix+'status=absent boot_verified=0'
    try:
        with path.open('rb') as f:
            heading=f.readline(80)
            row=f.readline(256).rstrip(b'\r\n')
        if heading.rstrip(b'\r\n')!=b'PRIVATE OWNER TRACE. Never publish or upload.':
            return prefix+'status=invalid boot_verified=0'
        hit=re.fullmatch(
            rb'stop=(explicit_zero|explicit_nonzero|normal_process_exit) code=(-?[0-9]{1,11}) '
            rb'entries=([0-9]{1,20}) leaves=([0-9]{1,20}) '
            rb'hle=([0-9]{1,20}) resumes=([0-9]{1,20}) '
            rb'coalesced=([0-9]{1,20}) unknown=([0-9]{1,20}) '
            rb'last=(none|enter|leave|resume|hle|unknown) depth=([0-9]{1,2})',
            row)
        if hit is None:return prefix+'status=invalid boot_verified=0'
        stop,code,*counts,last,depth=hit.groups()
        if ((stop==b'explicit_zero' and int(code)!=0) or
            (stop==b'explicit_nonzero' and int(code)==0) or
            (stop==b'normal_process_exit' and int(code)!=-1) or
            int(depth)>32):
            return prefix+'status=invalid boot_verified=0'
        names=('entries','leaves','hle','resumes','coalesced','unknown')
        fields=' '.join(k+'='+str(int(v)) for k,v in zip(names,counts))
        return (prefix+'status=ok '+fields+' stop='+stop.decode('ascii')+
                ' last='+last.decode('ascii')+' depth='+str(int(depth))+' boot_verified=0')
    except (OSError,ValueError,UnicodeError):
        return prefix+'status=invalid boot_verified=0'



def native_scope_owner_site_public(launch:Path)->str:
    """Fixed provenance of an explicit stop, never an address or symbol.

    A positive ordinal indexes only the public owner-observer *source*,
    not an original-game PC, function or generated translator artifact.
    """
    prefix='NATIVE_TRACE_OWNER_SITE '
    status=native_scope_trace_public(launch)
    if status=='NATIVE_SCOPE_TRACE status=absent boot_verified=0':
        return prefix+'status=absent boot_verified=0'
    if not status.startswith('NATIVE_SCOPE_TRACE status=ok '):
        return prefix+'status=invalid boot_verified=0'
    try:
        private=launch/'native_trace.private.txt'
        with private.open('rb') as f:
            heading=f.readline(80).rstrip(b'\r\n')
            row=f.readline(256).rstrip(b'\r\n')
            site=f.readline(64).rstrip(b'\r\n')
        if heading!=b'PRIVATE OWNER TRACE. Never publish or upload.':
            raise ValueError('private_heading')
        match=re.fullmatch(rb'owner_exit_site=([0-9]{1,5})',site)
        stop=re.match(rb'^stop=(explicit_zero|explicit_nonzero|normal_process_exit) code=(-?[0-9]{1,11}) ',row)
        if match is None or stop is None:
            raise ValueError('private_site_shape')
        ordinal=int(match.group(1))
        mode,raw_code=stop.groups()
        code=int(raw_code)
        if (ordinal>20000 or (ordinal and mode==b'normal_process_exit') or
                (ordinal and code<0)):
            raise ValueError('private_site_value')
        kind=('host' if mode==b'normal_process_exit' else
              'zero' if code==0 else
              'code_126' if code==126 else
              'code_83' if code==83 else 'other_nonzero')
        source='owner_observer' if ordinal else 'other'
        return (prefix+'status=ok source='+source+' ordinal='+str(ordinal)+
                ' code_class='+kind+' boot_verified=0')
    except (OSError,ValueError,UnicodeError):
        return prefix+'status=invalid boot_verified=0'


def native_scope_exit_origin_public(launch:Path)->str:
    """Only a static C++ file kind, never a guest symbol or source path."""
    prefix='NATIVE_TRACE_EXIT_ORIGIN '
    summary=native_scope_trace_public(launch)
    if summary=='NATIVE_SCOPE_TRACE status=absent boot_verified=0':
        return prefix+'status=absent boot_verified=0'
    if not summary.startswith('NATIVE_SCOPE_TRACE status=ok '):
        return prefix+'status=invalid boot_verified=0'
    kinds=('other','owner_observer','owner_support','runtime_source',
           'translated_function','translated_dispatch','runtime_header')
    try:
        private=launch/'native_trace.private.txt'
        with private.open('rb') as f:
            heading=f.readline(80).rstrip(b'\r\n')
            stop=f.readline(256).rstrip(b'\r\n')
            site=f.readline(64).rstrip(b'\r\n')
            kind=f.readline(64).rstrip(b'\r\n')
        if heading!=b'PRIVATE OWNER TRACE. Never publish or upload.':
            raise ValueError('exit_origin_heading')
        match=re.fullmatch(rb'exit_origin=([0-6])',kind)
        site_match=re.fullmatch(rb'owner_exit_site=(0|[1-9][0-9]{0,4})',site)
        if match is None or site_match is None:
            raise ValueError('exit_origin_shape')
        number=int(match.group(1))
        ordinal=int(site_match.group(1))
        if (ordinal>20000 or (number==1)!=(ordinal>0)):
            raise ValueError('exit_origin_owner_mismatch')
        return prefix+'status=ok category='+kinds[number]+' boot_verified=0'
    except (OSError,ValueError,UnicodeError):
        return prefix+'status=invalid boot_verified=0'

def one(s,old,new):
    if s.count(old)!=1 or new in s:raise BuildError('source_seam')
    return s.replace(old,new,1)

def portable_patch(root):
    ctx=root/'nWiiRuntime/include/runtime/cpu_context.h';rec=root/'nWiiRecomp/src/recompiler.cpp'
    a=ctx.read_text(encoding='utf-8');b=rec.read_text(encoding='utf-8')
    if a.count(CTX_NEW)==1 and b.count(SWAP_NEW)==2 and SWAP not in b:return
    if b.count(SWAP)!=2 or SWAP_NEW in b:raise BuildError('swap_seam')
    new_a=one(a,CTX,CTX_NEW);new_b=b.replace(SWAP,SWAP_NEW)
    ctx.write_text(new_a,encoding='utf-8');rec.write_text(new_b,encoding='utf-8')

def generated_patch(root,synthetic):
    main=root/'nWiiRuntime/src/core/main.cpp';cm=root/'CMakeLists.txt'
    changes={main:one(main.read_text(encoding='utf-8'),MAIN,MAIN_NEW),cm:one(cm.read_text(encoding='utf-8'),CMAKE,CMAKE_NEW)}
    if synthetic:
        # A bl can be emitted as a direct native function call. Patch the
        # translated target function's original-free entry, preserving its
        # optional debug logger but not depending on it to verify the swap.
        shards=sorted(root.glob('output_*.cpp'))
        if not shards or len(shards)>1024:
            raise BuildError('synthetic_function_seam')
        matches=[]
        for shard in shards:
            if shard.is_symlink() or not shard.is_file() or shard.stat().st_size>64*1024*1024:
                raise BuildError('synthetic_function_seam')
            body=shard.read_text(encoding='utf-8')
            if SYNTH_FUNCTION_ANCHOR in body:
                matches.append((shard,body))
        if len(matches)!=1 or matches[0][1].count(SYNTH_FUNCTION_ANCHOR)!=1:
            raise BuildError('synthetic_function_seam')
        target,source=matches[0]
        changes[target]=one(source,SYNTH_FUNCTION_ANCHOR,SYNTH_FUNCTION)
        interp=root/'nWiiRuntime/src/hle/interpreter.cpp';s=interp.read_text(encoding='utf-8')
        for anchor in INTERPRETER:
            s=one(s,anchor,anchor+'\n  if (std::getenv("UNDERCOVER_V426_SYNTHETIC")) std::_Exit(83);')
        changes[interp]=s
    for p,s in changes.items():p.write_text(s,encoding='utf-8')

def synthetic_dol():
    def d(op,rt,ra,imm):return op<<26|rt<<21|ra<<16|(imm&0xffff)
    def x(rt,ra,rb,xo):return 31<<26|rt<<21|ra<<16|rb<<11|xo<<1
    words=(d(15,4,0,0x8000),d(14,5,0,0x1000),d(15,3,0,0x1234),d(24,3,3,0x5678),x(3,4,5,662),x(6,4,5,534),0x48000009,0x4e800020,0x4e800020)
    raw=bytearray(256)
    for at,val in ((0,256),(0x48,ENTRY),(0x90,len(words)*4),(0xe0,ENTRY)):struct.pack_into('>I',raw,at,val)
    return bytes(raw)+struct.pack('>9I',*words)

def validate_pe(path):
    if not path.is_file() or path.is_symlink():raise BuildError('pe_file')
    size=path.stat().st_size
    with path.open('rb') as f:
        head=f.read(64)
        if len(head)!=64 or head[:2]!=b'MZ':raise BuildError('pe_dos')
        offset=struct.unpack_from('<I',head,0x3c)[0]
        if not 64<=offset<=min(size-24,1024*1024):raise BuildError('pe_offset')
        f.seek(offset);coff=f.read(24)
        if coff[:4]!=b'PE\0\0':raise BuildError('pe_magic')
        machine,n,_,_,_,optional,flags=struct.unpack_from('<HHIIIHH',coff,4)
        if machine!=0x8664 or not 1<=n<=96 or not 112<=optional<=4096 or not flags&2 or flags&0x2000:raise BuildError('pe_coff')
        if offset+24+optional+40*n>size:raise BuildError('pe_sections')
        opt=f.read(optional)
        if struct.unpack_from('<H',opt)[0]!=0x20b:raise BuildError('pe_optional')
        entry=struct.unpack_from('<I',opt,16)[0]
        image=struct.unpack_from('<I',opt,56)[0]
        if not 0<entry<image:raise BuildError('pe_entry')
        hits=0
        for _ in range(n):
            sec=f.read(40);virt,addr,raw_size,raw_at=struct.unpack_from('<IIII',sec,8)
            attr=struct.unpack_from('<I',sec,36)[0]
            if raw_size and (raw_at==0 or raw_at+raw_size>size):raise BuildError('pe_raw')
            if attr&0x20000000 and addr<=entry<addr+min(virt,raw_size):hits+=1
        if hits!=1:raise BuildError('pe_entry_section')

# The source-only offline translator is built separately, without SDL/TOML.
def translator_project(host,root,sc_overlay=False):
    def cm(p):return '"'+p.resolve().as_posix()+'"'
    files=[host/'offline_recompiler_driver_v6.cpp']+[root/p for p in (
        'nWiiRuntime/src/core/loader.cpp','nWiiAnalyzer/src/analyzer.cpp',
        'nWiiAnalyzer/src/dolphin_sigdb.cpp','nWiiAnalyzer/src/signature_scanner.cpp',
        'nWiiRecomp/src/symbols.cpp','nWiiRecomp/src/recompiler.cpp')]
    inc=[root/p for p in ('nWiiRuntime/include','nWiiAnalyzer/include','nWiiRecomp/include')]
    return ('cmake_minimum_required(VERSION 3.20)\nproject(PrivateTranslator LANGUAGES CXX)\n'
            'set(CMAKE_CXX_STANDARD 20)\nset(CMAKE_CXX_STANDARD_REQUIRED ON)\n'
            'add_executable(translator '+' '.join(map(cm,files))+')\n'
            'target_include_directories(translator PRIVATE '+' '.join(map(cm,inc))+')\n'
            'target_compile_definitions(translator PRIVATE NOMINMAX'+(' UNDERCOVER_NATIVE_SC_OVERLAY' if sc_overlay else '')+')\n'
            'target_compile_options(translator PRIVATE /bigobj /utf-8 /Zc:__cplusplus)\n'
            'add_executable(dol_equivalence '+cm(host/'check_wii_dol_equivalence_v436.cpp')+' '+cm(root/'nWiiRuntime/src/core/loader.cpp')+')\n'
            'target_include_directories(dol_equivalence PRIVATE '+cm(host)+' '+cm(root/'nWiiRuntime/include')+')\n'
            'target_compile_definitions(dol_equivalence PRIVATE NOMINMAX)\n'
            'target_compile_options(dol_equivalence PRIVATE /utf-8 /Zc:__cplusplus)\n')

def command(args,log,seconds,env=None,cwd=None,timeout_status=None):
    # Exit code 124 alone cannot tell a guest return from host timeout.
    # Preserve the old integer return contract for every build stage.
    if timeout_status is not None:
        if not isinstance(timeout_status,dict):raise ValueError('timeout status')
        timeout_status['expired']=False
    with log.open('wb') as f:
        p=subprocess.Popen([str(a) for a in args],stdout=f,stderr=subprocess.STDOUT,env=env,cwd=cwd)
        try:return p.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            if timeout_status is not None:timeout_status['expired']=True
            if os.name=='nt':subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15,check=False)
            else:p.kill()
            p.wait(timeout=15);return 124

_MSVC_ERROR_CODE=re.compile(rb'\b(?:fatal )?error (C[0-9]{4}|LNK[0-9]{4}|MSB[0-9]{4}):',re.I)

def bounded_msvc_errors(log:Path)->tuple[tuple[str,int],...]:
    """Report only public compiler error IDs, never source, paths or operands.

    The private Windows game-code build may contain original instruction
    bytes and proprietary code in its compiler log. Inspect that log inside
    the private runner, with a hard read cap and a fixed small output set.
    No log excerpts are printed or exported.
    """
    if not isinstance(log,Path) or not log.is_file() or log.is_symlink():
        return ()
    counts:dict[str,int]={}
    budget=32*1024*1024
    with log.open('rb') as f:
        while budget:
            piece=f.readline(min(4096,budget))
            if not piece:break
            budget-=len(piece)
            for match in _MSVC_ERROR_CODE.finditer(piece):
                code=match.group(1).decode('ascii').upper()
                if code not in counts and len(counts)>=12:continue
                counts[code]=min(9999,counts.get(code,0)+1)
    return tuple(sorted(counts.items()))

def run_stage(name,args,work,seconds,**kwargs):
    # Child exit 124 is not evidence that our deadline expired. Use the
    # same explicit timeout witness as the native execution auditor.
    status={}
    print(f'V426_WINDOWS_STAGE_BEGIN stage={name}',flush=True)
    stage_timer=private_timing_begin(name)
    stage_outcome='exception'
    try:
        rc=command(args,work/(name+'.log'),seconds,timeout_status=status,**kwargs)
        # Default-off timing must be observationally inert. The original
        # run_stage() successful-return path did not inspect status at all.
        if stage_timer is not None:
            stage_outcome=private_timing_outcome(rc,status['expired'])
    finally:
        private_timing_finish(name,stage_timer,stage_outcome)
    if rc:
        reason='timeout' if status['expired'] else 'failed'
        print(f'V426_WINDOWS_STAGE stage={name} passed=0 reason={reason}',flush=True)
        if name=='native_build':
            # Numeric MSVC/linker error classes only. Never print raw output.
            for code,count in bounded_msvc_errors(work/'native_build.log'):
                print(f'V426_WINDOWS_MSVC_DIAG code={code} count={count}',flush=True)
        raise BuildError(name+'_'+reason)
    print(f'V426_WINDOWS_STAGE stage={name} passed=1',flush=True)

def callback_activation_contract(generated: Path, env: dict[str, str] | None = None,
                                 *, include_time: bool = False) -> None:
    """Fail closed if the private V1402 native route cannot be activated.

    Recheck the independently installed metadata before MSVC linking, and
    the exact native launch flags after composition. Never print private
    header bytes, function addresses, register values, or file paths.
    """
    header=generated/'nWiiRuntime/include/undercover/v958_private_second_ack.h'
    if (header.is_symlink() or not header.is_file() or
            header.stat().st_size>1024*1024):
        raise BuildError('success_callback_activation')
    try:
        private=header.read_text(encoding='utf-8')
    except (OSError,ValueError,UnicodeError) as exc:
        raise BuildError('success_callback_activation') from exc
    macros=(
        '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n',
        '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n',
        '#define UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD 1\n',
        '#define UNDERCOVER_V1048_PRIVATE_THIRD_ALARM 1\n',
        '#define UNDERCOVER_V1095_PRIVATE_AFTER_ALARM 1\n',
    )
    if type(include_time) is not bool:
        raise BuildError('success_callback_activation')
    if include_time:
        macros += ('#define UNDERCOVER_V1103_PRIVATE_POSTALARM_TIME 1\n',)
    if any(private.count(m)!=1 for m in macros):
        raise BuildError('success_callback_activation')
    if env is not None:
        required=(
            'UNDERCOVER_V1028_THIRD_TRANSFER',
            'UNDERCOVER_V1400_SUCCESS_THIRD',
            'UNDERCOVER_V1048_THIRD_ALARM',
            'UNDERCOVER_V1095_AFTER_ALARM',
        )
        if include_time:
            required += ('UNDERCOVER_V1103_POSTALARM_TIME',)
        if (type(env) is not dict or
                any(env.get(k)!='1' for k in required)):
            raise BuildError('success_callback_activation')


def native_call_trace_enabled() -> bool:
    """Trace only when a private owner runner explicitly requests its summary."""
    return os.environ.get('UNDERCOVER_NATIVE_TRACE_SUMMARY') == '1'

def native_call_trace_launch_flag(synthetic: bool, trace_capture: bool) -> str:
    """No synthetic fixture depends on optional [CALL] debug logging.

    The synthetic PowerPC swap witness executes in the native dispatch
    loop, while original owner mode retains its explicit trace opt-ins.
    """
    if type(synthetic) is not bool or type(trace_capture) is not bool:
        raise ValueError('trace_mode')
    if synthetic:
        if trace_capture:
            raise ValueError('synthetic_trace_capture')
        return '0'
    if trace_capture:
        return '0'
    return '1' if native_call_trace_enabled() else '0'



def trace_v1402_callback_control(exe:Path,dol:Path,config:Path,
                                 launch:Path,env:dict[str,str],
                                 run=command,trace_enabled:bool=True,
                                 call_debug:bool=False,replay:bool=False,
                                 silenced:bool=False)->str:
    """Compare V1402 against failed V1403 in one original traced PE.

    This is only an optional, failure-only private owner diagnostic. It
    removes the runtime V1103 extension flag from a fresh child process,
    preserving the compiled executable, original and previous ABI observer.
    Each launch also has a distinct sandbox path, so outcomes are correlated,
    not a pure one-variable experiment. A/B/A replay probes run-order warm-up.
    With silenced=True, the pinned runtime still enters trace_call(), but the
    non-code NWII_TRACE_ONLY sentinel prevents its stdout/formatting side effect.
    A successful control does not authenticate V1403 or game boot.
    """
    if (type(trace_enabled) is not bool or type(call_debug) is not bool or
            type(replay) is not bool or type(silenced) is not bool or
            (replay and (trace_enabled or call_debug or silenced)) or
            (silenced and (trace_enabled or not call_debug)) or
            (trace_enabled and call_debug) or
            not all(isinstance(p,Path) for p in (exe,dol,config,launch)) or
            not isinstance(env,dict) or 'NWII_TRACE_ONLY' in env or
            env.get('NWII_TRACE')!='1' or
            env.get('NWII_TRACE_CALLS')!='0' or
            env.get('UNDERCOVER_V1103_POSTALARM_TIME')!='1' or
            env.get('UNDERCOVER_V1095_AFTER_ALARM')!='1' or
            env.get('UNDERCOVER_V1048_THIRD_ALARM')!='1'):
        raise BuildError('v1403_control_activation')
    control=launch/('v1402-control-untraced-replay' if replay else
                    'v1402-control-debug-silenced' if silenced else
                    'v1402-control-debug-calls' if call_debug else
                    'v1402-control' if trace_enabled else
                    'v1402-control-untraced')
    if control.exists() or control.is_symlink():
        raise BuildError('v1403_control_replay')
    control.mkdir()
    flags=env.copy()
    flags.pop('UNDERCOVER_V1103_POSTALARM_TIME')
    flags.update(NWII_TRACE='1' if trace_enabled else '0',
                 NWII_TRACE_CALLS='1' if call_debug else '0',
                 NWII_TRACE_OUT=str(control),USERPROFILE=str(control),
                 HOME=str(control))
    if silenced:
        # NWiiRecomp 595f176: trace_call returns before any printing when
        # NWII_TRACE_ONLY excludes the translated Wii 0x80000000..0x93FFFFFF
        # code range. Do not silently hide unexpected call rows in the auditor.
        flags['NWII_TRACE_ONLY']='FFFFFFFF'
    timed={}
    rc=run([exe,dol,config],control/'private.log',20,env=flags,
           cwd=control,timeout_status=timed)
    private=control/'private.log'
    if (not private.is_file() or private.is_symlink() or
            private.stat().st_size>8*1024*1024 or
            'expired' not in timed or type(timed['expired']) is not bool):
        raise BuildError('v1403_control_log')
    raw=private.read_bytes()
    # The previously successful V1402 owner configured pinned debug [CALL].
    # The strict filter retains malformed rows and post-terminal activity.
    # Advisory only: determine whether the raw strict witness would pass
    # without removing canonical [CALL] lines. A filtered pass alone must not
    # be mistaken for an execution-path difference between launch modes.
    raw_strict=call_rows_removed=False
    if call_debug and not silenced:
        from trace_calls import audit_view
        _,raw_strict=inspect_success_callback(raw,rc,timed['expired'])
        filtered=audit_view(raw)
        call_rows_removed=filtered!=raw
        raw=filtered
    # The audit may tolerate unrelated prefix rows, so a supposedly silenced
    # trace must explicitly refuse *any* [CALL] row, even before the prefix.
    unexpected_call=silenced and any(row.startswith(b'[CALL] ')
                                    for row in raw.splitlines())
    _,ok=inspect_success_callback(raw,rc,timed['expired'])
    if unexpected_call:
        ok=False
    if ok:
        reason='matched'
    elif unexpected_call:
        reason='silenced_call_output'
    else:
        from windows_success_callback_v1402 import refusal_category
        reason=refusal_category(raw,rc,timed['expired'])
    # Only a fixed reason category and binary evidence leave the runner.
    # Addresses, stage logs and translated original code remain private.
    print('V1403_CONTROL_'+native_scope_trace_public(control),flush=True)
    print('V1403_CONTROL_'+native_scope_owner_site_public(control),flush=True)
    print('V1403_CONTROL_'+native_scope_exit_origin_public(control),flush=True)
    return ('V1403_WINDOWS_CALLBACK_CONTROL same_image=1 '
            f'trace={int(trace_enabled)} time_disabled=1 '
            f'verified={int(ok)} reason={reason} '
            + (f'raw_strict={int(raw_strict)} '
               f'call_rows_removed={int(call_rows_removed)} '
               if call_debug and not silenced else '')
            + f'calls={int(call_debug)}' +
            (' silenced=1' if silenced else '') +
            (' replay=1' if replay else '') + ' boot_verified=0')

def optional_call_trace(work: Path, launch: Path, symbols: Path,
                        rc: int, timed_out: bool) -> str:
    """Best-effort diagnostic; never determine the owner-original audit result.

    Raw trace and subprocess output stay in private scratch. Only a strictly
    validated numeric summary or fixed unavailable status reaches public CI.
    """
    unavailable='NATIVE_CALL_TRACE status=unavailable boot_verified=0'
    trace_args=[sys.executable,HOST/'trace_calls.py',
                '--log',launch/'private.log','--symbols',symbols,
                '--exit-code',str(rc),
                '--private-report',work/'native-call-trace.private.txt']
    if timed_out:
        trace_args.append('--timed-out')
    try:
        status={}
        trace_rc=command(trace_args,work/'native_call_trace.log',30,
                         timeout_status=status)
        if trace_rc or status['expired']:
            return unavailable
        line=(work/'native_call_trace.log').read_text(encoding='utf-8').strip()
        if re.fullmatch(
                r'NATIVE_CALL_TRACE status=ok entries=[0-9]+ distinct_sample=[0-9]+ '
                r'unique_capped=[01] mapped_entries=[0-9]+ main_name_seen=[01] '
                r'after_alarm_entries=[0-9]+ '
                r'stop=(timeout|exception|nonzero_exit|deliberate_exit|zero_ambiguous) boot_verified=0',
                line):
            return line
    except (OSError, ValueError, UnicodeError):
        pass
    return unavailable


def owner_scope(scope,synthetic):
    try:patches,observer,_=contract(scope,synthetic)
    except ValueError as e:raise BuildError('owner_scope') from e
    return patches,observer

def audit_owner_start(raw,rc,scope):
    owner_scope(scope,False)
    return audit(raw,rc,scope)

def transfer_abi_scope(enabled: bool, *, frontier: bool, time: bool,
                       post_ack: bool, second_ack: bool, native_rfi: bool,
                       second_vector: bool, second_dispatch: bool,
                       shared: bool, success: bool, progression: bool,
                       synthetic: bool, scope: str) -> None:
    """Reject unverified V1040 modes before touching private game inputs."""
    if type(enabled) is not bool:
        raise BuildError('transfer_abi_scope')
    if not enabled:
        return
    flags=(frontier,time,post_ack,second_ack,native_rfi,second_vector,
           second_dispatch,shared,success,progression,synthetic)
    if (any(type(x) is not bool for x in flags) or
            not all(flags[:7]) or shared!=success or progression or synthetic or
            scope!='os-si-handler-time'):
        raise BuildError('transfer_abi_scope')


def progression_contract(env: dict[str, str]) -> dict[str, str]:
    """Fail before any expensive private translation when native flags drift.

    This is only a host-source contract; passing it cannot establish original
    game execution or native RFI. Diagnostics reveal no private input data.
    """
    try:
        prepared=full_image_environment(env)
        for stage in STAGES:
            stage_environment(prepared,stage)
    except ValueError as exc:
        raise BuildError('progression_environment') from exc
    return prepared


def select_sram_profile(scope, wireless_return=False):
    """Match the explicit synthetic fixture to the original read witness."""
    if type(wireless_return) is not bool:
        raise BuildError('sram_profile_mode')
    if wireless_return:
        if scope!='os-si-handler-time' or not requires_sram_profile(scope):
            raise BuildError('sram_profile_mode')
        return wireless_zero_fixture(),'wireless-zero'
    return (sram_fixture() if requires_sram_profile(scope) else bytes(64)),None

def build(root,work,dol=None,elf=None,scope='startup',legacy_loader=False,legacy_ticks=False,owner_time_suffix=False,owner_transfer_prefix=False,owner_transfer_return=False,owner_transfer_suffix=False,owner_alarm_return=False,owner_alarm_suffix=False,owner_callback_prefix=False,owner_progression_matrix=False,owner_callback_time=False,owner_callback_frontier=False,owner_wireless_wrapper=False,owner_wireless_write=False,owner_combined_callback=False,owner_handler_return=False,owner_native_rfi=False,owner_native_second_vector=False,owner_native_second_dispatch=False,owner_native_second_ack=False,owner_native_post_ack=False,owner_native_second_time=False,owner_native_second_frontier=False,owner_native_shared_post_ack=False,owner_native_success_frontier=False,owner_native_transfer_abi=False,owner_native_success_third=False,owner_native_success_alarm=False,owner_native_success_callback=False,owner_native_success_time=False,owner_native_success_wireless_frontier=False,owner_native_success_wireless=False,owner_native_success_suffix=False,owner_native_success_handler_return=False,owner_native_success_rfi=False,owner_native_success_dispatch=False,owner_native_success_ack=False,owner_native_success_ack_helper=False,owner_native_success_ack_callback=False):
    if os.name!='nt':raise BuildError('windows_required')
    root=root.resolve();work=work.absolute()
    if work.exists() or work.is_symlink() or root==work or root in work.resolve().parents:raise BuildError('fresh_work')
    synthetic=dol is None
    if synthetic!=(elf is None):raise BuildError('input_pair')
    if owner_handler_return and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_callback_time,owner_callback_frontier,owner_wireless_wrapper,owner_wireless_write,owner_combined_callback,owner_progression_matrix))):raise BuildError('handler_return_scope')
    if owner_combined_callback and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_callback_time,owner_callback_frontier,owner_wireless_wrapper,owner_wireless_write,owner_progression_matrix))):raise BuildError('combined_callback_scope')
    if owner_wireless_write and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_callback_time,owner_callback_frontier,owner_wireless_wrapper,owner_progression_matrix))):raise BuildError('wireless_write_scope')
    if owner_wireless_wrapper and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_callback_time,owner_callback_frontier,owner_progression_matrix))):raise BuildError('wireless_wrapper_scope')
    if owner_callback_frontier and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_callback_time,owner_progression_matrix))):raise BuildError('callback_frontier_scope')
    if owner_callback_time and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_progression_matrix))):raise BuildError('callback_time_scope')
    if owner_native_rfi and (synthetic or scope!='os-si-handler-time' or any((
        owner_time_suffix,owner_transfer_prefix,owner_transfer_return,
        owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,
        owner_callback_prefix,owner_callback_time,owner_callback_frontier,
        owner_wireless_wrapper,owner_wireless_write,owner_combined_callback,
        owner_handler_return))):
        raise BuildError('native_rfi_scope')
    if owner_native_second_vector and (
            not owner_native_rfi or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        # Never install the original second vector into an earlier lane.
        # This is a separate native process, not a 16th synthetic milestone.
        raise BuildError('second_vector_scope')
    if owner_native_second_dispatch and (
            not owner_native_second_vector or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        # Never enable the post-vector continuation in an earlier mode.
        raise BuildError('second_dispatch_scope')
    if owner_native_second_ack and (
            not owner_native_second_dispatch or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        raise BuildError('second_ack_scope')
    if owner_native_post_ack and (
            not owner_native_second_ack or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        raise BuildError('post_ack_scope')
    if owner_native_shared_post_ack and not owner_native_success_frontier and (
            not owner_native_post_ack or owner_native_second_time or
            owner_native_second_frontier or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        # Successful shared completion is a separate original-code experiment.
        raise BuildError('shared_post_ack_scope')
    if owner_native_second_time and (
            not owner_native_post_ack or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        # Never extend a pre-ACK image or accept a synthetic native time return.
        raise BuildError('second_time_scope')
    if owner_native_second_frontier and (
            not owner_native_second_time or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time'):
        # The callsite is original but must remain unexecuted. Reuse the
        # complete V975 source path and exclusive second SI token.
        raise BuildError('second_frontier_scope')
    if owner_native_success_frontier and (
            not owner_native_shared_post_ack or not owner_native_second_frontier or
            not owner_native_second_time or not owner_native_post_ack or
            not owner_native_second_ack or not owner_native_rfi or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time'):
        # V995 composes only the separately authenticated V993 and V981
        # predecessors; default and other private scopes stay unchanged.
        raise BuildError('success_frontier_scope')
    if type(owner_native_success_third) is not bool or (owner_native_success_third and
        (not owner_native_transfer_abi or not owner_native_success_frontier or
         not owner_native_shared_post_ack or owner_progression_matrix or synthetic or
         scope!='os-si-handler-time')):
        raise BuildError('success_third_scope')
    if type(owner_native_success_alarm) is not bool or (owner_native_success_alarm and (
            not owner_native_success_third or not owner_native_transfer_abi or
            not owner_native_success_frontier or not owner_native_shared_post_ack or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_alarm_scope')
    if type(owner_native_success_callback) is not bool or (owner_native_success_callback and (
            not owner_native_success_alarm or not owner_native_success_third or
            not owner_native_transfer_abi or not owner_native_success_frontier or
            not owner_native_shared_post_ack or owner_progression_matrix or synthetic or
            scope!='os-si-handler-time')):
        raise BuildError('success_callback_scope')
    if type(owner_native_success_time) is not bool or (owner_native_success_time and (
            not owner_native_success_callback or not owner_native_success_alarm or
            not owner_native_success_third or not owner_native_transfer_abi or
            not owner_native_success_frontier or not owner_native_shared_post_ack or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_time_scope')
    if type(owner_native_success_wireless_frontier) is not bool or (owner_native_success_wireless_frontier and (
            not owner_native_success_time or not owner_native_success_callback or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_wireless_frontier_scope')
    if type(owner_native_success_wireless) is not bool or (owner_native_success_wireless and (
            not owner_native_success_wireless_frontier or not owner_native_success_time or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_wireless_scope')
    if type(owner_native_success_suffix) is not bool or (owner_native_success_suffix and (
            not owner_native_success_wireless or not owner_native_success_wireless_frontier or
            not owner_native_success_time or owner_progression_matrix or synthetic or
            scope!='os-si-handler-time')):
        raise BuildError('success_suffix_scope')
    if type(owner_native_success_handler_return) is not bool or (owner_native_success_handler_return and (
            not owner_native_success_suffix or not owner_native_success_wireless or
            not owner_native_success_wireless_frontier or not owner_native_success_time or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_handler_return_scope')
    if type(owner_native_success_rfi) is not bool or (owner_native_success_rfi and (
            not owner_native_success_handler_return or not owner_native_success_suffix or
            not owner_native_success_wireless or not owner_native_success_time or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_rfi_scope')
    if type(owner_native_success_dispatch) is not bool or (owner_native_success_dispatch and (
            not owner_native_success_rfi or not owner_native_success_handler_return or
            not owner_native_success_suffix or not owner_native_success_wireless or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_dispatch_scope')
    if type(owner_native_success_ack) is not bool or (owner_native_success_ack and (
            not owner_native_success_dispatch or not owner_native_success_rfi or
            not owner_native_success_handler_return or not owner_native_success_time or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_ack_scope')
    if type(owner_native_success_ack_helper) is not bool or (owner_native_success_ack_helper and (
            not owner_native_success_ack or not owner_native_success_dispatch or
            not owner_native_success_rfi or not owner_native_success_time or
            owner_progression_matrix or synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_ack_helper_scope')
    if type(owner_native_success_ack_callback) is not bool or (owner_native_success_ack_callback and (
            not owner_native_success_ack_helper or not owner_native_success_ack or
            not owner_native_success_dispatch or not owner_native_success_rfi or
            not owner_native_success_time or owner_progression_matrix or
            synthetic or scope!='os-si-handler-time')):
        raise BuildError('success_ack_callback_scope')
    transfer_abi_scope(
        owner_native_transfer_abi,
        frontier=owner_native_second_frontier, time=owner_native_second_time,
        post_ack=owner_native_post_ack, second_ack=owner_native_second_ack,
        native_rfi=owner_native_rfi, second_vector=owner_native_second_vector,
        second_dispatch=owner_native_second_dispatch,
        shared=owner_native_shared_post_ack, success=owner_native_success_frontier,
        progression=owner_progression_matrix, synthetic=synthetic, scope=scope)
    if owner_progression_matrix and (synthetic or scope!='os-si-handler-time' or any((owner_time_suffix,owner_transfer_prefix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix))):raise BuildError('progression_scope')
    try: suffix_env=launch_overlay(scope,synthetic,owner_time_suffix)
    except ValueError as e:raise BuildError('suffix_scope') from e
    try: transfer_plan=make_transfer_plan(scope,synthetic,owner_transfer_prefix,owner_time_suffix,owner_transfer_return,owner_transfer_suffix,owner_alarm_return,owner_alarm_suffix,owner_callback_prefix,owner_callback_time,owner_callback_frontier,owner_wireless_wrapper,owner_wireless_write,owner_combined_callback,owner_handler_return or owner_progression_matrix or owner_native_rfi)
    except ValueError as e:raise BuildError('transfer_scope') from e
    if owner_progression_matrix:
        progression_contract(transfer_plan.env)
    extra_patches,observer=owner_scope(scope,synthetic)
    if requires_exi_profile(scope) and legacy_ticks:raise BuildError('exi_requires_native_ticks')
    if not synthetic and hashlib.sha256(dol.read_bytes()).hexdigest()!=OWNER_SHA:raise BuildError('owner_dol')
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()!=PIN:raise BuildError('pin')
    if subprocess.check_output(['git','-C',str(root),'status','--porcelain'],text=True).strip():raise BuildError('dirty_upstream')
    work.mkdir(parents=True)
    symbols=work/'symbols.csv'
    if synthetic:
        dol=work/'synthetic.dol';dol.write_bytes(synthetic_dol());symbols.write_text(f'Name,Location,Size\nfn_{ENTRY:08X},{ENTRY:08X},32\nfn_{NEXT:08X},{NEXT:08X},4\n',encoding='utf-8')
    elif scope in REPORT_SCOPES:run_stage('symbols',[sys.executable,HOST/'make_v586_bat_roots.py',dol,elf,symbols],work,120)
    else:run_stage('symbols',[sys.executable,HOST/'make_private_elf_symbol_map.py',elf,symbols],work,120)
    for patch in ('apply_psq_indexed_patch','apply_psq_estimate_and_gqr_v5','apply_verified_elf_spans_v6')+extra_patches:
        run_stage(patch,[sys.executable,HOST/(patch+'.py'),root],work,60)
    if not legacy_ticks:
        run_stage('native_tick_labels',[sys.executable,HOST/'apply_native_tick_v438.py',root],work,60)
    if requires_exi_profile(scope):
        run_stage('exi_tick_labels',[sys.executable,HOST/'apply_exi_tick_v497.py',root,'emitter'],work,60)
    if requires_si_profile(scope):
        run_stage('si_tick_labels',[sys.executable,HOST/'apply_si_tick_v515.py',root,'emitter'],work,60)
    if scope in ('os-dsp-return',*REPORT_SCOPES):
        run_stage('aram_tick_labels',[sys.executable,HOST/'apply_aram_binding_v553.py',root,'emitter'],work,60)
    if scope in REPORT_SCOPES:
        run_stage('bat_roots',[sys.executable,HOST/'apply_bat_roots_v586.py',root],work,60)
        run_stage('report_table',[sys.executable,HOST/'apply_report_table_v594.py',root,dol,elf],work,60)
    if scope in EXTERNAL_SCOPES:
        helper_args=['--first-ack-helper'] if scope in EXTERNAL_SCOPES[2:] else []
        run_stage('si_roots',[sys.executable,HOST/'apply_si_roots_v669.py',root,dol,elf,*helper_args,*transfer_plan.analyzer],work,120)
    portable_patch(root)
    trace_capture=(not synthetic and os.environ.get('UNDERCOVER_NATIVE_TRACE_CAPTURE')=='1')
    if trace_capture:
        # Owner-only, explicitly requested source instrumentation. No guest
        # fragment is authored here; the pinned public generator is patched.
        run_stage('native_trace_emitter',
                  [sys.executable,HOST.parent/'hle_bootstrap/apply_call_trace.py',root],
                  work,60)
    sc_overlay=requires_sc_overlay(scope)
    src=work/'translator-src';src.mkdir();(src/'CMakeLists.txt').write_text(translator_project(HOST,root,sc_overlay),encoding='utf-8')
    tb=work/'translator-build';gen=['-G','Visual Studio 17 2022','-A','x64']
    run_stage('translator_config',['cmake','-S',src,'-B',tb,*gen],work,180)
    run_stage('translator_build',['cmake','--build',tb,'--config','Release','--parallel','2'],work,600)
    if not legacy_loader:
        run_stage('dol_equivalence',[tb/'Release/dol_equivalence.exe',dol],work,60)
    generated=work/'generated';generated.mkdir()
    run_stage('translation',[tb/'Release/translator.exe',dol,symbols,generated,'--strict-symbol-spans',*(['--native-sc-overlay'] if sc_overlay else []),*(['--native-external-overlay-preflight'] if requires_external_overlay(scope) else []),'--generate',root/'nWiiRuntime'],work,1200)
    shards=list(generated.glob('output_*.cpp'))
    if len(shards)<(1 if synthetic else 20) or not (generated/'main_output.cpp').is_file():raise BuildError('shards')
    swaps=0
    for shard in shards:
        source=shard.read_text(encoding='utf-8')
        if 'UNIMPLEMENTED Opcode' in source or SWAP in source:raise BuildError('generated_opcode')
        swaps+=source.count(SWAP_NEW)
    if synthetic and swaps!=2:raise BuildError('synthetic_swap')
    generated_patch(generated,synthetic)
    if trace_capture:
        # Host main() may return before the first translated CPU scope.
        run_stage('native_trace_host_entry',
                  [sys.executable,HOST.parent/'hle_bootstrap/apply_host_main_trace.py',
                   generated],work,60)
    if not synthetic:
        observer_inputs=[dol,elf,generated] if scope in REPORT_SCOPES else [dol,generated]
        run_stage('startup_observer',[sys.executable,HOST/observer,*observer_inputs],work,1200 if scope in EXTERNAL_SCOPES else 900 if scope=='os-arena-clear' else 600 if scope=='os-report' else 180)
        if requires_external_overlay(scope):
            run_stage('external_observer',[sys.executable,HOST/'prepare_v663_external_entry.py',dol,elf,generated],work,300)
            if scope in EXTERNAL_SCOPES[1:]:
                run_stage('si_dispatch_observer',[sys.executable,HOST/'prepare_v667_si_dispatch.py',dol,elf,generated],work,300)
            if scope in EXTERNAL_SCOPES[2:]:
                run_stage('si_ack_observer',[sys.executable,HOST/'prepare_v672_si_ack_route.py',dol,elf,generated],work,300)
                run_stage('si_helper_observer',[sys.executable,HOST/'prepare_v680_si_helper.py',dol,elf,generated],work,300)
                run_stage('si_second_observer',[sys.executable,HOST/'prepare_v688_si_second.py',dol,elf,generated],work,300)
                run_stage('si_nested_observer',[sys.executable,HOST/'prepare_v693_si_nested.py',dol,elf,generated],work,300)
                if scope in ('os-si-os-leaves','os-si-handler-time'):
                    run_stage('si_os_leaf_observer',[sys.executable,HOST/'prepare_v709_os_leaves.py',dol,elf,generated],work,300)
                if scope=='os-si-handler-time':
                    # Compose the already authenticated Linux handler return
                    # and the ordinal-3 time helper before compilation.
                    # Neither installer executes or fabricates guest code.
                    run_stage('handler_return_observer',[sys.executable,HOST/'prepare_v726_handler_return.py',dol,elf,generated],work,300)
                    run_stage('handler_time_observer',[sys.executable,HOST/'prepare_v742_handler_time.py',dol,elf,generated],work,300)
                    for stage,script in transfer_plan.observers:
                        inputs=[generated] if stage=='transfer_suffix_observer' else [dol,elf,generated]
                        run_stage(stage,[sys.executable,HOST/script,*inputs],work,300)
                    if owner_handler_return or owner_progression_matrix or owner_native_rfi:
                        # Preserve the authentic original pre-exception CPU.
                        # Disabled in all existing 15-stage launch environments.
                        run_stage('rfi_context_bridge',
                                  [sys.executable,HOST/'prepare_windows_rfi_context_bridge.py',
                                   generated,'--install'],work,300)
                    if owner_native_rfi:
                        # Reuse the Linux owner-original RFI witness and
                        # patch the same verified native labels on Windows.
                        run_stage('native_rfi_observer',
                                  [sys.executable,HOST/'prepare_windows_native_rfi_v926.py',
                                   dol,elf,generated],work,600)
                    if owner_native_second_vector:
                        # Privately authenticate and hook the real V939 vector,
                        # trampoline and dispatcher only after V926's verified
                        # Windows saved-context / RFI route has been installed.
                        run_stage('second_vector_observer',
                                  [sys.executable,HOST/'prepare_windows_second_vector_v949.py',
                                   dol,elf,generated],work,600)
                    if owner_native_second_dispatch:
                        # Compose 193 verified dispatcher labels only after
                        # Windows V926 RFI and V939 vector are installed.
                        run_stage('second_dispatch_observer',
                                  [sys.executable,HOST/'prepare_windows_second_dispatch_v954.py',
                                   dol,elf,generated],work,600)
                    if owner_native_second_ack:
                        # Exclusive native second-token handoff after verified handler entry.
                        run_stage('second_ack_observer',
                                  [sys.executable,HOST/'prepare_windows_second_ack_v960.py',
                                   dol,elf,generated],work,600)
                    if owner_native_second_frontier:
                        # V981 must compose the original time/helper pass with
                        # frontier=True from the unmodified V960 predecessor,
                        # not attempt a second V975 installation.
                        if owner_native_success_frontier:
                            # Reuse one private V960 source, not a second installer.
                            if owner_native_success_ack_callback:
                                compare_index=os.environ.get('UNDERCOVER_PRIVATE_INSTALLER_COMPARE')=='1'
                                run_stage('success_ack_callback_observer',
                                          [sys.executable,HOST/'prepare_windows_success_ack_callback_v1462.py',
                                           dol,elf,generated,*(['--compare-owner-index'] if compare_index else [])],
                                          work,1800 if compare_index else 600)
                                if compare_index:
                                    from private_installer_equivalence import public_row
                                    try:
                                        row=public_row(work/'success_ack_callback_observer.log')
                                    except (OSError,ValueError) as exc:
                                        raise BuildError('installer_equivalence') from exc
                                    print(row,flush=True)
                            elif owner_native_success_ack_helper:
                                run_stage('success_ack_helper_observer',
                                          [sys.executable,HOST/'prepare_windows_success_ack_helper_v1461.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_ack:
                                run_stage('success_ack_observer',
                                          [sys.executable,HOST/'prepare_windows_success_ack_v1460.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_dispatch:
                                run_stage('success_dispatch_observer',
                                          [sys.executable,HOST/'prepare_windows_success_dispatch_v1450.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_rfi:
                                run_stage('success_rfi_observer',
                                          [sys.executable,HOST/'prepare_windows_success_rfi_v1440.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_handler_return:
                                run_stage('success_handler_return_observer',
                                          [sys.executable,HOST/'prepare_windows_success_handler_return_v1430.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_suffix:
                                run_stage('success_suffix_observer',
                                          [sys.executable,HOST/'prepare_windows_success_suffix_v1422.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_wireless:
                                run_stage('success_wireless_observer',
                                          [sys.executable,HOST/'prepare_windows_success_wireless_v1421.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_wireless_frontier:
                                run_stage('success_wireless_frontier_observer',
                                          [sys.executable,HOST/'prepare_windows_success_frontier_v1420.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_time:
                                run_stage('success_time_observer',
                                          [sys.executable,HOST/'prepare_windows_success_time_v1403.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_callback:
                                run_stage('success_callback_observer',
                                          [sys.executable,HOST/'prepare_windows_success_callback_v1402.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_alarm:
                                run_stage('success_alarm_observer',
                                          [sys.executable,HOST/'prepare_windows_success_alarm_v1401.py',
                                           dol,elf,generated],work,600)
                            elif owner_native_success_third:
                                run_stage('success_third_observer',
                                          [sys.executable,HOST/'prepare_windows_success_third_v1400.py',
                                           dol,elf,generated],work,600)
                            else:
                                run_stage('success_frontier_observer',
                                          [sys.executable,HOST/'prepare_windows_success_frontier_v995.py',
                                           dol,elf,generated],work,600)
                        else:
                            run_stage('second_frontier_observer',
                                      [sys.executable,HOST/'prepare_windows_second_frontier_v981.py',
                                       dol,elf,generated],work,600)
                    elif owner_native_second_time:
                        # Exact original V975 third-handler time call, separately gated.
                        run_stage('second_time_observer',
                                  [sys.executable,HOST/'prepare_windows_second_time_v975.py',
                                   dol,elf,generated],work,600)
                    elif owner_native_post_ack:
                        if owner_native_shared_post_ack:
                            # The successful original completion calls the
                            # already authenticated time root at its second
                            # direct site. V993 admits that eighth edge only.
                            run_stage('post_ack_shared_observer',
                                      [sys.executable,HOST/'prepare_windows_shared_completion_v993.py',
                                       dol,elf,generated],work,600)
                        else:
                            # Preserve the seven-edge V970 experiment intact.
                            run_stage('post_ack_helper_leaves_observer',
                                      [sys.executable,HOST/'prepare_windows_second_time_v975.py',
                                       dol,elf,generated],work,600)
            run_stage('external_translation_audit',[sys.executable,HOST/'audit_v662_external_overlay.py',dol,generated],work,300)
        if scope=='os-si-handler-time' and (owner_handler_return or owner_progression_matrix or owner_native_rfi):
            # Read-only native-label and direct-edge proof for scheduler,
            # reschedule and context RFI loader. No RFI execution claim.
            run_stage('dispatcher_epilogue_preflight',[sys.executable,HOST/'prepare_v921_windows_dispatcher_epilogue.py',dol,elf,generated],work,300)
        if scope in REPORT_SCOPES:
            run_stage('report_translation_audit',[sys.executable,HOST/'audit_v594_report_translation.py',dol,elf,generated],work,300)
            run_stage('bat_translation_audit',[sys.executable,HOST/'audit_v584_bat_translation.py',dol,generated],work,300)
    if not legacy_loader:
        run_stage('strict_runtime_loader',[sys.executable,HOST/'apply_dol_loader_v431.py',generated],work,60)
    if owner_native_success_callback:
        callback_activation_contract(generated,include_time=owner_native_success_time)
    if owner_native_success_ack:
        # Fail before MSVC when a supposedly composed private original route
        # does not actually include the V1167 witness and bus labels.
        private=generated/'nWiiRuntime/include/undercover/v958_private_second_ack.h'
        if private.is_symlink() or not private.is_file() or private.stat().st_size>1024*1024 or \
           private.read_text(encoding='utf-8').count('#define UNDERCOVER_V1167_PRIVATE_THIRD_ACK 1\n')!=1:
            raise BuildError('success_ack_activation')
    if owner_native_success_ack_helper:
        # Prove the V1175 native observer was installed, not just requested.
        private=generated/'nWiiRuntime/include/undercover/v958_private_second_ack.h'
        if private.is_symlink() or not private.is_file() or private.stat().st_size>1024*1024 or \
           private.read_text(encoding='utf-8').count('#define UNDERCOVER_V1175_PRIVATE_ACK_HELPER 1\n')!=1:
            raise BuildError('success_ack_helper_activation')
    if owner_native_success_ack_callback:
        # Compile only with the genuine callback target and nested helper
        # label metadata installed by the single-pass V1176 original route.
        private=generated/'nWiiRuntime/include/undercover/v958_private_second_ack.h'
        helper=generated/'nWiiRuntime/include/undercover/v1175_private_ack_helper.h'
        if private.is_symlink() or helper.is_symlink() or not private.is_file() or not helper.is_file() or \
           private.stat().st_size>1024*1024 or helper.stat().st_size>1024*1024 or \
           private.read_text(encoding='utf-8').count('#define UNDERCOVER_V1180_PRIVATE_ACK_CALLBACK 1\n')!=1 or \
           'HeldAckCallbackExpectation callback_expected{' not in helper.read_text(encoding='utf-8'):
            raise BuildError('success_ack_callback_activation')
    if trace_capture:
        # After every original observer, rewrite actual C++ exit sites to
        # snapshot the bounded private call stack without changing return code.
        run_stage('native_trace_exits',
                  [sys.executable,HOST.parent/'hle_bootstrap/apply_generated_exit_trace.py',
                   generated,'--require-owner-observer'],work,120)
    out=work/'native-build'
    run_stage('native_config',['cmake','-S',generated,'-B',out,*gen,'-DCMAKE_CXX_FLAGS_RELEASE=/Od /DNDEBUG /bigobj /utf-8 /Zc:__cplusplus /DUNDERCOVER_WII_GUEST_ONLY_DISPATCH='+('0' if legacy_ticks else '1')+(' /DUNDERCOVER_V1402_EXPECT_CALLBACK=1' if owner_native_success_callback else '')+(' /DUNDERCOVER_V1403_EXPECT_TIME=1' if owner_native_success_time else '')+(' /DUNDERCOVER_V1460_EXPECT_ACK=1' if owner_native_success_ack else '')+(' /DUNDERCOVER_V1461_EXPECT_HELPER=1' if owner_native_success_ack_helper else '')+(' /DUNDERCOVER_V1462_EXPECT_ACK_CALLBACK=1' if owner_native_success_ack_callback else '')+(' /DNWII_CALL_TRACE=1' if trace_capture else ''),'-DCMAKE_C_FLAGS_RELEASE=/Od /DNDEBUG'],work,600)
    run_stage('native_build',['cmake','--build',out,'--config','Release','--target','UndercoverWiiLocal','--parallel','2'],work,5400)
    exe=out/'Release/UndercoverWiiLocal.exe';validate_pe(exe)
    print(f'V426_WINDOWS_LINK linked=1 platform=windows-x64 synthetic={int(synthetic)} boot_verified=0',flush=True)
    launch=work/'launch';launch.mkdir();config=launch/'config.toml';config.write_text('[system]\nplatform = "Wii"\n[input]\nmode = 6\n',encoding='utf-8')
    env={k:v for k,v in os.environ.items() if k.upper() in ('PATH','SYSTEMROOT','WINDIR','COMSPEC','TEMP','TMP','PATHEXT')}
    env.update(NWII_HEADLESS='1',NWII_TRACE_CALLS=native_call_trace_launch_flag(synthetic,trace_capture),SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',USERPROFILE=str(launch),HOME=str(launch))
    if trace_capture:
        env.update(NWII_TRACE='1',NWII_TRACE_OUT=str(launch))
    env.update(launch_flags(scope,synthetic))
    env.update(suffix_env)
    env.update(transfer_plan.env)
    if owner_native_rfi and not owner_progression_matrix:
        # Only the standalone original RFI run activates capture here.
        # The combined mode keeps capture disabled for all 15 predecessors.
        # saved-frame capture and the genuine V932 pending-source path.
        env.update(UNDERCOVER_V751_CAPTURE='1',
                   UNDERCOVER_V926_WINDOWS_RFI='1',
                   UNDERCOVER_V932_PENDING_RFI='1')
        if owner_native_second_vector:
            env['UNDERCOVER_V939_SECOND_VECTOR']='1'
            if owner_native_second_dispatch:
                env['UNDERCOVER_V951_SECOND_DISPATCH']='1'
                if owner_native_second_ack:
                    env['UNDERCOVER_V958_SECOND_ACK']='1'
                    if owner_native_post_ack:
                        # Reuse the same authenticated V958 original native
                        # handler and preserve the second token through its
                        # immediate original post-W1C helper return.
                        env['UNDERCOVER_V967_POST_ACK']='1'
                        if not owner_native_second_time:
                            if owner_native_shared_post_ack:
                                env['UNDERCOVER_V989_SHARED_COMPLETION']='1'
                                if not owner_native_success_frontier:
                                    env['UNDERCOVER_V989_PREDICATES']='1'
                            else:
                                env['UNDERCOVER_V970_POST_HELPER_LEAVES']='1'
                            env['UNDERCOVER_V970_POST_ACK_SEAM']='1'
                        if owner_native_second_time:
                            env['UNDERCOVER_V975_SECOND_TIME']='1'
                            if owner_native_second_frontier:
                                env['UNDERCOVER_V981_SECOND_FRONTIER']='1'
                                if owner_native_transfer_abi:
                                    env.update(UNDERCOVER_V1034_QUEUE_DETAIL='1',
                                               UNDERCOVER_V1040_SIX_ARGS='1')
                                if owner_native_success_frontier:
                                    env.update(UNDERCOVER_V989_SHARED_COMPLETION='1',
                                               UNDERCOVER_V995_SUCCESS_FRONTIER='1')
                                    if owner_native_success_third:
                                        env.update(UNDERCOVER_V1028_THIRD_TRANSFER='1',
                                                   UNDERCOVER_V1400_SUCCESS_THIRD='1')
                                        if owner_native_success_alarm:
                                            env['UNDERCOVER_V1048_THIRD_ALARM']='1'
                                            if owner_native_success_callback:
                                                env['UNDERCOVER_V1095_AFTER_ALARM']='1'
                                                if owner_native_success_time:
                                                    env['UNDERCOVER_V1103_POSTALARM_TIME']='1'
                                                    if owner_native_success_wireless_frontier:
                                                        env['UNDERCOVER_V1111_POSTALARM_FRONTIER']='1'
                                                        if owner_native_success_wireless:
                                                            env['UNDERCOVER_V1118_POSTALARM_WIRELESS']='1'
                                                            if owner_native_success_suffix:
                                                                env['UNDERCOVER_V1123_POSTALARM_SUFFIX']='1'
                                                                if owner_native_success_handler_return:
                                                                    env.update(UNDERCOVER_V1132_POSTALARM_RETURN='1',
                                                                               UNDERCOVER_V1139_POSTALARM_HANDLER='1',
                                                                               UNDERCOVER_V1145_POSTALARM_HANDLER_RETURN='1')
                                                                    if owner_native_success_rfi:
                                                                        env['UNDERCOVER_V1151_HELD_EPILOGUE']='1'
                                                                        if owner_native_success_dispatch:
                                                                            env['UNDERCOVER_V1158_HELD_DISPATCH']='1'
                                                                            if owner_native_success_ack:
                                                                                env['UNDERCOVER_V1167_THIRD_ACK']='1'
                                                                                if owner_native_success_ack_helper:
                                                                                    env['UNDERCOVER_V1175_ACK_HELPER']='1'
                                                                                    if owner_native_success_ack_callback:
                                                                                        env['UNDERCOVER_V1180_ACK_CALLBACK']='1'
    if owner_native_success_callback:
        callback_activation_contract(generated,env,include_time=owner_native_success_time)
    if owner_native_success_ack and env.get('UNDERCOVER_V1167_THIRD_ACK')!='1':
        raise BuildError('success_ack_activation')
    if owner_native_success_ack_helper and env.get('UNDERCOVER_V1175_ACK_HELPER')!='1':
        raise BuildError('success_ack_helper_activation')
    if owner_native_success_ack_callback and env.get('UNDERCOVER_V1180_ACK_CALLBACK')!='1':
        raise BuildError('success_ack_callback_activation')
    if requires_exi_profile(scope):
        profile=launch/'exi-test-profile.txt'
        sram,sram_mode=select_sram_profile(scope,owner_native_success_wireless)
        if sram_mode is not None:
            env['UNDERCOVER_V1224_SRAM_EXPECT']=sram_mode
        create_exi_profile(profile,encode_exi_profile(0xbeef0010,1,0x12345678,8,sram))
        env['UNDERCOVER_V501_EXI_PROFILE']=str(profile)
        print('V505_EXI_TEST_PROFILE created=1 synthetic=1 bytes=64',flush=True)
    if requires_si_profile(scope):
        profile=launch/'si-test-profile.txt'
        if owner_native_shared_post_ack:
            # Successful-response shared completion is a separate original
            # branch: preserve the first cold port-0 no-response witness,
            # while admitting a deterministic synthetic type on port 1.
            # Reuse the pre-existing V1012 tested profile, never synthesize
            # a guest SI transfer or change the seven-edge V970/V975 path.
            from write_si_profile_v1012 import render as render_si_profile
            si_bytes=render_si_profile('port1-present').encode('ascii')
        else:
            si_bytes=b'UNDERCOVER_SI_PROFILE_V1\nlatency=00000008\nport0=absent\nport1=absent\nport2=absent\nport3=absent\n'
        with profile.open('xb') as f:f.write(si_bytes)
        env['UNDERCOVER_V518_SI_PROFILE']=str(profile)
        if owner_native_shared_post_ack:
            print('V993_WINDOWS_SI_PROFILE cold_port0_absent=1 port1_present=1 synthetic=1 boot_verified=0',flush=True)
    if owner_progression_matrix:
        try:
            env=progression_contract(env)
            run_progression(exe,dol,config,launch,env,command)
            if owner_native_rfi:
                # Same compiled original image; only fresh-process flags differ.
                run_post_rfi(exe,dol,config,launch,env,command)
        except ProgressionFailure as exc:raise BuildError('progression_'+str(exc).replace('-','_')) from exc
        print('V429_WINDOWS_OWNER_SCOPE scope=os-si-handler-time verified=1 boot_verified=0',flush=True)
        print('V426_WINDOWS_START synthetic=0 verified=1 boot_verified=0',flush=True)
        print('V436_WINDOWS_LOADER strict=1 equivalence=1 launch_verified=1 boot_verified=0',flush=True)
        print('V441_WINDOWS_TICKS corrected=1 launch_verified=1 boot_verified=0',flush=True)
        return
    launch_status={}
    launch_timer=private_timing_begin('native_execution')
    launch_outcome='exception'
    try:
        rc=command([exe,dol,config],launch/'private.log',20,env=env,cwd=launch,
                   timeout_status=launch_status)
        if launch_timer is not None:
            launch_outcome=private_timing_outcome(rc,launch_status['expired'])
    finally:
        private_timing_finish('native_execution',launch_timer,launch_outcome)
    if (launch/'private.log').stat().st_size>8*1024*1024:raise BuildError('launch_log')
    raw=(launch/'private.log').read_bytes()
    if trace_capture:
        print(native_scope_trace_public(launch),flush=True)
        if owner_native_success_time:
            print(native_scope_owner_site_public(launch),flush=True)
            print(native_scope_exit_origin_public(launch),flush=True)
    # Do not let NWiiRecomp [CALL] instrumentation alter exact guest-witness
    # ordering. Keep the original raw file exclusively for private diagnosis;
    # strip only canonical pinned-runtime trace rows from the audit view.
    if not synthetic and env.get('NWII_TRACE_CALLS')=='1':
        from trace_calls import audit_view
        raw=audit_view(raw)
    # Optional diagnostics must never mask the original guest execution audit.
    if not synthetic and native_call_trace_enabled() and not trace_capture:
        print(optional_call_trace(work,launch,symbols,rc,launch_status['expired']),
              flush=True)
    if synthetic:
        markers=[l for l in raw.splitlines() if l.startswith(b'V426_SYNTHETIC_SWAP')]
        ok=(not launch_status['expired'] and rc==0 and
            markers==[b'V426_SYNTHETIC_SWAP verified=1'])
    else:
        if owner_native_success_ack_callback:
            row,ok=inspect_success_ack_callback(raw,rc,launch_status['expired'])
        elif owner_native_success_ack_helper:
            row,ok=inspect_success_ack_helper(raw,rc,launch_status['expired'])
        elif owner_native_success_ack:
            row,ok=inspect_success_ack(raw,rc,launch_status['expired'])
        elif owner_native_success_dispatch:
            row,ok=inspect_success_dispatch(raw,rc,launch_status['expired'])
        elif owner_native_success_rfi:
            row,ok=inspect_success_rfi(raw,rc,launch_status['expired'])
        elif owner_native_success_handler_return:
            row,ok=inspect_success_handler_return(raw,rc,launch_status['expired'])
        elif owner_native_success_suffix:
            row,ok=inspect_success_suffix(raw,rc,launch_status['expired'])
        elif owner_native_success_wireless:
            row,ok=inspect_success_wireless(raw,rc,launch_status['expired'])
        elif owner_native_success_wireless_frontier:
            row,ok=inspect_success_wireless_frontier(raw,rc,launch_status['expired'])
        elif owner_native_success_time:
            row,ok=inspect_success_time(raw,rc,launch_status['expired'])
        elif owner_native_success_callback:
            row,ok=inspect_success_callback(raw,rc,launch_status['expired'])
        elif owner_native_success_alarm:
            row,ok=inspect_success_alarm(raw,rc,launch_status['expired'])
        elif owner_native_success_third:
            row,ok=inspect_success_third(raw,rc,launch_status['expired'])
        elif owner_native_transfer_abi:
            if owner_native_success_frontier:
                row,ok=inspect_success_transfer_abi(raw,rc,launch_status['expired'])
            else:
                row,ok=inspect_transfer_abi(raw,rc,launch_status['expired'])
        elif owner_native_success_frontier:
            row,ok=inspect_success_frontier(raw,rc,launch_status['expired'])
        elif owner_native_second_frontier:
            row,ok=inspect_second_frontier(raw,rc,launch_status['expired'])
        elif owner_native_second_time:
            row,ok=inspect_second_time(raw,rc,launch_status['expired'])
        elif owner_native_shared_post_ack:
            row,ok=inspect_shared_post_ack(raw,rc,launch_status['expired'])
        elif owner_native_post_ack:
            row,ok=inspect_post_ack(raw,rc,launch_status['expired'])
        elif owner_native_second_ack:
            row,ok=inspect_second_ack(raw,rc,launch_status['expired'])
        elif owner_native_second_dispatch:
            row,ok=inspect_second_dispatch(raw,rc,launch_status['expired'])
        elif owner_native_second_vector:
            row,ok=inspect_second_vector(raw,rc,launch_status['expired'])
        elif owner_native_rfi:
            row,ok=inspect_native_rfi(raw,rc,launch_status['expired'])
        elif owner_handler_return:
            row,ok=inspect_handler_return(raw,rc,launch_status['expired'])
        elif owner_combined_callback:
            row,ok=inspect_combined_callback(raw,rc,launch_status['expired'])
        elif owner_wireless_write:
            row,ok=inspect_wireless_write(raw,rc,launch_status['expired'])
        elif owner_wireless_wrapper:
            row,ok=inspect_wireless_wrapper(raw,rc,launch_status['expired'])
        elif owner_callback_frontier:
            row,ok=inspect_callback_frontier(raw,rc,launch_status['expired'])
        elif owner_callback_time:
            row,ok=inspect_callback_time(raw,rc,launch_status['expired'])
        elif owner_callback_prefix:
            row,ok=inspect_callback_prefix(raw,rc,launch_status['expired'])
        elif owner_alarm_suffix:
            row,ok=inspect_alarm_suffix(raw,rc,launch_status['expired'])
        elif owner_alarm_return:
            row,ok=inspect_alarm_return(raw,rc,launch_status['expired'])
        elif owner_transfer_suffix:
            row,ok=inspect_transfer_suffix(raw,rc,launch_status['expired'])
        elif owner_transfer_return:
            row,ok=inspect_transfer_return(raw,rc,launch_status['expired'])
        elif owner_transfer_prefix:
            row,ok=inspect_transfer(raw,rc,launch_status['expired'])
        elif owner_time_suffix:
            row,ok=inspect_suffix(raw,rc,launch_status['expired'])
        else:
            row,ok=audit_owner_start(raw,rc,scope)
        print(row,flush=True)
        if owner_native_success_time and not ok and trace_capture:
            # One same-image V1402 control launch isolates the V1103 runtime
            # extension from instrumentation, compile flags and linked code.
            print(trace_v1402_callback_control(
                exe,dol,config,launch,env),flush=True)
            # Same immutable PE, same original DOL and success-route flags.
            # If this untraced control succeeds while the traced one fails,
            # investigate native trace perturbation, not OS-time logic.
            print(trace_v1402_callback_control(
                exe,dol,config,launch,env,trace_enabled=False),flush=True)
            # Restore V1402's previously authenticated debug [CALL] mode
            # with native scope capture off, preserving the same original PE.
            print(trace_v1402_callback_control(
                exe,dol,config,launch,env,trace_enabled=False,
                call_debug=True),flush=True)
            # Retain the debug-call branch but suppress actual [CALL] output,
            # separating stream side effects from the entry-guard path.
            print(trace_v1402_callback_control(
                exe,dol,config,launch,env,trace_enabled=False,
                call_debug=True,silenced=True),flush=True)
            # A/B/silent/A: test possible launch-order warm-up.
            print(trace_v1402_callback_control(
                exe,dol,config,launch,env,trace_enabled=False,
                replay=True),flush=True)
        if owner_native_success_third:
            # Report every original launch's longest strictly audited prefix,
            # intended terminal and independently observed wireless count.
            import windows_original_prefix_census
            planned=next(name for enabled,name in (
                (owner_native_success_ack_callback,'v1462'),
                (owner_native_success_ack_helper,'v1461'),
                (owner_native_success_ack,'v1460'),
                (owner_native_success_dispatch,'v1450'),
                (owner_native_success_rfi,'v1440'),
                (owner_native_success_handler_return,'v1430'),
                (owner_native_success_suffix,'v1422'),
                (owner_native_success_wireless,'v1421'),
                (owner_native_success_wireless_frontier,'v1420'),
                (owner_native_success_time,'v1403'),
                (owner_native_success_callback,'v1402'),
                (owner_native_success_alarm,'v1401'),
                (owner_native_success_third,'v1400'),
            ) if enabled)
            print(windows_original_prefix_census.summary(raw,rc,launch_status['expired'],planned=planned),flush=True)
            print(windows_original_prefix_census.wireless_regression(raw),flush=True)
        if owner_native_success_time and not ok:
            # Failures do not erase an independently validated earlier guest
            # return. Both summaries contain ONLY fixed categories/capped
            # cardinalities, not actual private instruction data or addresses.
            from windows_original_fault_census_v1403 import profile as original_fault_profile
            print(original_fault_profile(raw,rc,launch_status['expired']),flush=True)
            # Public upstream dispatcher signatures are source-defined
            # observations only, never original guest execution proof.
            from windows_original_runtime_reason_v1403 import observe as original_host_observe
            print(original_host_observe(raw,rc),flush=True)
            from windows_original_runtime_reason_v1403 import lifecycle as original_host_lifecycle
            print(original_host_lifecycle(raw,rc),flush=True)
            # Diagnostic categories cannot authenticate OS-time execution.
            # Only fixed enums and bounded mismatch bits leave the owner job.
            from windows_success_time_v1403 import refusal_category as time_refusal_category, time_metadata_mask
            reason=time_refusal_category(raw,rc,launch_status['expired'])
            print('V1403_WINDOWS_TIME_DIAG reason='+reason+
                  ' boot_verified=0',flush=True)
            if reason=='time_metadata':
                mask=time_metadata_mask(raw,rc,launch_status['expired'])
                print(f'V1403_WINDOWS_TIME_FIELDS mismatch_mask={mask} boot_verified=0',flush=True)
        if (owner_native_success_wireless and
                not (owner_native_success_suffix or
                     owner_native_success_handler_return or
                     owner_native_success_rfi or
                     owner_native_success_dispatch or
                     owner_native_success_ack or
                     owner_native_success_ack_helper or
                     owner_native_success_ack_callback) and not ok):
            # The first genuine wireless setter continuation may differ
            # from historical visit/store predictions. Strict original
            # inspect() still exclusively determines acceptance.
            from windows_success_wireless_return_v1421 import (
                refusal_category as wireless_refusal_category,
                wireless_metadata_mask,
            )
            reason=wireless_refusal_category(raw,rc,launch_status['expired'])
            print('V1421_WINDOWS_WIRELESS_DIAG reason='+reason+
                  ' boot_verified=0',flush=True)
            if reason=='wireless_metadata':
                mask=wireless_metadata_mask(raw,rc,launch_status['expired'])
                print(f'V1421_WINDOWS_WIRELESS_FIELDS mismatch_mask={mask} boot_verified=0',flush=True)
        if owner_native_success_callback and not owner_native_success_time and not ok:
            # Original-free bounded classification only; inspect() remains
            # authoritative and no malformed/guest-origin row is printed.
            from windows_success_callback_v1402 import refusal_category,callback_metadata_mask
            reason=refusal_category(raw,rc,launch_status['expired'])
            print('V1402_WINDOWS_CALLBACK_DIAG reason='+reason+
                  ' boot_verified=0',flush=True)
            if reason=='callback_metadata':
                # Expose only fixed count-field mismatch bits, never raw
                # guest data or the actual private callback log row.
                mask=callback_metadata_mask(raw,rc,launch_status['expired'])
                print(f'V1402_WINDOWS_CALLBACK_FIELDS mismatch_mask={mask} boot_verified=0',flush=True)
        if scope in REPORT_SCOPES:
            from report_diagnostic_v643 import diagnostic as report_diag
            from audit_v591_memory_init import mapper_diagnostic
            mapping=b'V612_MAPPING_PROFILE accepted=1 mem1=24 mem2=64 mapped_mem2=52 ipc_kib=512 synthetic=1'
            mapping_ok=raw.splitlines().count(mapping)==1
            print(f'V612_MAPPING_LAUNCH verified={int(mapping_ok)}',flush=True)
            ok=ok and mapping_ok
            for diag in (report_diag(raw,rc),mapper_diagnostic(raw,rc)):
                if diag:print(diag,flush=True)
        if scope in ('os-dsp-sc','os-dsp-return'):
            from audit_v575_dsp_sc_frontier import frontier
            census,diag=frontier(raw,rc if 0<=rc<=255 else 255)
            print(census,flush=True)
            if diag:print(diag,flush=True)
        elif scope in ('os-si-sample','os-si-return','os-sram','os-thread','os-audio','os-dsp-stage'):
            from audit_v524_si_sampling import diagnostic
            diag=diagnostic(raw,rc)
            if diag:print(diag,flush=True)
        if scope=='os-si-handler-time':
            if owner_native_success_ack_callback:
                from windows_success_ack_callback_v1462 import diagnostic as handler_time_diagnostic
            elif owner_native_success_ack_helper:
                from windows_success_ack_helper_v1461 import diagnostic as handler_time_diagnostic
            elif owner_native_success_ack:
                from windows_success_ack_v1460 import diagnostic as handler_time_diagnostic
            elif owner_native_success_dispatch:
                from windows_success_dispatch_v1450 import diagnostic as handler_time_diagnostic
            elif owner_native_success_rfi:
                from windows_success_rfi_v1440 import diagnostic as handler_time_diagnostic
            elif owner_native_success_handler_return:
                from windows_success_handler_return_v1430 import diagnostic as handler_time_diagnostic
            elif owner_native_success_suffix:
                from windows_success_suffix_v1422 import diagnostic as handler_time_diagnostic
            elif owner_native_success_wireless:
                from windows_success_wireless_return_v1421 import diagnostic as handler_time_diagnostic
            elif owner_native_success_wireless_frontier:
                from windows_success_wireless_frontier_v1420 import diagnostic as handler_time_diagnostic
            elif owner_native_success_time:
                from windows_success_time_v1403 import diagnostic as handler_time_diagnostic
            elif owner_native_success_callback:
                from windows_success_callback_v1402 import diagnostic as handler_time_diagnostic
            elif owner_native_success_alarm:
                from windows_success_alarm_v1401 import diagnostic as handler_time_diagnostic
            elif owner_native_success_third:
                from windows_success_third_v1400 import diagnostic as handler_time_diagnostic
            elif owner_native_transfer_abi:
                if owner_native_success_frontier:
                    from windows_transfer_abi_v1040 import diagnostic_success as handler_time_diagnostic
                else:
                    from windows_transfer_abi_v1040 import diagnostic as handler_time_diagnostic
            elif owner_native_success_frontier:
                from windows_success_frontier_v995 import diagnostic as handler_time_diagnostic
            elif owner_native_second_frontier:
                from windows_second_frontier_v981 import diagnostic as handler_time_diagnostic
            elif owner_native_second_time:
                from windows_second_time_v975 import diagnostic as handler_time_diagnostic
            elif owner_native_shared_post_ack:
                from windows_shared_completion_v993 import diagnostic as handler_time_diagnostic
            elif owner_native_post_ack:
                from windows_post_ack_v970 import diagnostic as handler_time_diagnostic
            elif owner_native_second_ack:
                from windows_second_ack_v960 import diagnostic as handler_time_diagnostic
            elif owner_native_second_dispatch:
                from windows_second_dispatch_v954 import diagnostic as handler_time_diagnostic
            elif owner_native_second_vector:
                from windows_second_vector_v949 import diagnostic as handler_time_diagnostic
            elif owner_native_rfi:
                from windows_native_rfi_v926 import diagnostic as handler_time_diagnostic
            elif owner_handler_return:
                from windows_handler_return_v763 import diagnostic as handler_time_diagnostic
            elif owner_combined_callback:
                from windows_combined_callback_v762 import diagnostic as handler_time_diagnostic
            elif owner_wireless_write:
                from windows_wireless_write_v761 import diagnostic as handler_time_diagnostic
            elif owner_wireless_wrapper:
                from windows_wireless_wrapper_v760 import diagnostic as handler_time_diagnostic
            elif owner_callback_frontier:
                from windows_callback_frontier_v759 import diagnostic as handler_time_diagnostic
            elif owner_callback_time:
                from windows_callback_time_v758 import diagnostic as handler_time_diagnostic
            elif owner_callback_prefix:
                from windows_callback_prefix_v756 import diagnostic as handler_time_diagnostic
            elif owner_alarm_suffix:
                from windows_alarm_suffix_v755 import diagnostic as handler_time_diagnostic
            elif owner_alarm_return:
                from windows_alarm_return_v754 import diagnostic as handler_time_diagnostic
            elif owner_transfer_suffix:
                from windows_transfer_suffix_v753 import diagnostic as handler_time_diagnostic
            elif owner_transfer_return:
                from windows_transfer_return_v752 import diagnostic as handler_time_diagnostic
            elif owner_transfer_prefix:
                from windows_transfer_prefix_v751 import diagnostic as handler_time_diagnostic
            elif owner_time_suffix:
                from windows_time_suffix_v750 import diagnostic as handler_time_diagnostic
            else:
                from audit_v742_handler_time import diagnostic as handler_time_diagnostic
            for line in raw.splitlines():
                if handler_time_diagnostic(line):print(line.decode(),flush=True)
        if scope=='os-si-os-leaves':
            from audit_v709_os_leaves import public_diagnostic
            for line in raw.splitlines():
                if public_diagnostic(line):print(line.decode(),flush=True)
        elif scope in EXTERNAL_SCOPES:
            # Use module-wide import. Function-local import shadows prior
            # re.fullmatch() within this long build driver.
            for line in raw.splitlines():
                if re.fullmatch(rb'V663_EXTERNAL_INVALID reason=[1-9] stage=[0-6]|V663_EXTERNAL_PENDING active=[0-9]{1,10}|V670_VECTOR_REFUSAL mask=[0-9]{1,4}|V678_DISPATCH_REFUSAL mask=[0-9]{1,3} gpr_mask=[0-9]{1,10}|V667_SI_DISPATCH_INVALID reason=[1-6] stage=[0-6]|V672_SI_ACK_INVALID reason=[1-6] trace=[0-8]|V673_SI_ACK_CALL ordinal=[0-9]{1,2} kind=[0-2]|V677_SI_ACK_WRITE_INVALID trace=[1-7]|V680_SI_HELPER_INVALID reason=[0-5] stage=[0-4]|V680_SI_HELPER_STAGE n=[1-3]|V688_SI_SECOND_INVALID reason=[0-5] stage=[0-4] trace=[0-8]|V688_SI_SECOND_CALL ordinal=[0-9]{1,2} kind=[1-2]|V688_SI_SECOND_STAGE n=[1-3]|V688_SI_SECOND_ACK n=1|V693_SI_NESTED_INVALID reason=[0-5] stage=[0-4] trace=[0-8]|V693_SI_NESTED_CALL ordinal=[0-9]{1,2} kind=[1-2]|V693_SI_NESTED_STAGE n=[1-3]|V693_SI_NESTED_ACK n=1|V697_SI_READ_INVALID trace=[0-8]|V697_SI_ACCESS_INVALID width=[1248] integer=[01]|V711_POST_CONTROL kind=[1-3] channel=[0-3] geometry=[01] type=[01] mask=[01] reserved=[01]',line):
                    print(line.decode(),flush=True)
        # The result below remains scoped to the selected original prefix.
        # It never prints private instruction bytes or guest register state.
        ok=ok and not launch_status['expired']
        if scope=='os-si-os-leaves':
            from windows_boot_frontier_v722 import frontier
            print(frontier(raw,rc,launch_status['expired'],ok),flush=True)
        print(f'V429_WINDOWS_OWNER_SCOPE scope={scope} verified={int(ok)} boot_verified=0',flush=True)
    print(f'V426_WINDOWS_START synthetic={int(synthetic)} verified={int(ok)} boot_verified=0',flush=True)
    if not ok:raise BuildError('launch_gate')
    print(f'V436_WINDOWS_LOADER strict={int(not legacy_loader)} equivalence={int(not legacy_loader)} launch_verified=1 boot_verified=0',flush=True)
    print(f'V441_WINDOWS_TICKS corrected={int(not legacy_ticks)} launch_verified=1 boot_verified=0',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('upstream',type=Path);p.add_argument('work',type=Path);p.add_argument('--owner-dol',type=Path);p.add_argument('--owner-elf',type=Path);p.add_argument('--owner-scope',choices=tuple(SCOPES),default='startup');p.add_argument('--legacy-loader',action='store_true');p.add_argument('--legacy-ticks',action='store_true');p.add_argument('--owner-time-suffix',action='store_true',help='Opt-in first refused post-time original handler call; never a boot assertion');p.add_argument('--owner-transfer-prefix',action='store_true',help='Opt-in original fourth-call SI transfer prefix; stop before next unadmitted call or MMIO');p.add_argument('--owner-transfer-return',action='store_true',help='Opt-in original fourth SI transfer return with native device; stop before handler resume instruction');p.add_argument('--owner-transfer-suffix',action='store_true',help='Resume original SI handler after fourth transfer; stop before next unadmitted call or BLR');p.add_argument('--owner-alarm-return',action='store_true',help='Opt-in fifth original SI alarm cancellation return; not a handler return or game boot');p.add_argument('--owner-alarm-suffix',action='store_true',help='Opt-in bounded post-alarm SI handler until next refused call or BLR; no game boot');p.add_argument('--owner-callback-prefix',action='store_true',help='Opt-in first original SI callback prefix and compiler save; not callback return or boot');p.add_argument('--owner-progression-matrix',action='store_true',help='One full Windows image, separately launch successive authenticated SI service boundaries');p.add_argument('--owner-callback-time',action='store_true',help='Continue genuine callback from compiler save through original OS time helper return');p.add_argument('--owner-callback-frontier',action='store_true',help='Continue original callback through system-time helper to next genuine wireless service callsite');p.add_argument('--owner-wireless-wrapper',action='store_true',help='Continue original wireless wrapper to its return or authentic EXI-lock callsite');p.add_argument('--owner-wireless-write',action='store_true',help='Execute original wireless EXI lock, 44-byte SRAM write, unlock and setter return using host device model');p.add_argument('--owner-combined-callback',action='store_true',help='Continue original wireless setter into callback suffix and ABI restore/outer dispatch; never handler return');p.add_argument('--owner-handler-return',action='store_true',help='Opt-in genuine callback, handler suffix, original restore, and original dispatcher return; not RFI or boot');p.add_argument('--owner-native-rfi',action='store_true',help='Opt-in owner-original Windows scheduler, OSLoadContext, native RFI and pending SI second vector; never a boot claim');p.add_argument('--owner-native-second-vector',action='store_true',help='Opt-in post-RFI original vector and trampoline; requires --owner-native-rfi without progression matrix');p.add_argument('--owner-native-second-dispatch',action='store_true',help='Opt-in owner-original Windows second SI dispatcher through handler entry; requires native RFI and second vector');p.add_argument('--owner-native-second-ack',action='store_true',help='Opt-in owner-original Windows second SI W1C to first successor label; requires original second dispatcher');p.add_argument('--owner-native-post-ack',action='store_true',help='Opt-in owner-original Windows second ACK helper return; requires native second SI ACK');p.add_argument('--owner-native-second-time',action='store_true',help='Opt-in original post-ACK time helper and three unchanged shared OS leaves; requires native post-ACK');p.add_argument('--owner-native-second-frontier',action='store_true',help='Opt-in original post-time next SI transfer callsite; stop before the original fourth call');a=p.parse_args()
    try:build(a.upstream,a.work,a.owner_dol.resolve() if a.owner_dol else None,a.owner_elf.resolve() if a.owner_elf else None,a.owner_scope,a.legacy_loader,a.legacy_ticks,a.owner_time_suffix,a.owner_transfer_prefix,a.owner_transfer_return,a.owner_transfer_suffix,a.owner_alarm_return,a.owner_alarm_suffix,a.owner_callback_prefix,a.owner_progression_matrix,a.owner_callback_time,a.owner_callback_frontier,a.owner_wireless_wrapper,a.owner_wireless_write,a.owner_combined_callback,a.owner_handler_return,a.owner_native_rfi,a.owner_native_second_vector,a.owner_native_second_dispatch,a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)
    except BuildError as e:
        print('V426_WINDOWS_FAILED reason='+str(e));return 1
    except (OSError,ValueError,struct.error,subprocess.SubprocessError):
        print('V426_WINDOWS_FAILED reason=host_error');return 1
    return 0
if __name__=='__main__':raise SystemExit(main())
