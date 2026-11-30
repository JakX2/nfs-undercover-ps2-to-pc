#!/usr/bin/env python3
"""Default-off, original-free harness for a controlled native trace-flag A/B.

The caller supplies ONE privately compiled executable and ONE input image.
This helper does not translate or compile anything, and has no owner workflow.
It keeps private stdout and native scope traces in separate scratch folders;
only bounded, redacted outcome categories may be printed by its caller.

A/B within an instrumented executable isolates NWII_TRACE_CALLS conditional
on that executable. It does NOT prove an uninstrumented binary is equivalent.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
from typing import Callable, Mapping

from windows_full_build_v426 import command, native_scope_trace_public

MAX_CONFIG = 1024 * 1024
MAX_LOG = 8 * 1024 * 1024
DIFFERING_ENV = frozenset(
    ("NWII_TRACE_CALLS", "NWII_TRACE_OUT", "HOME", "USERPROFILE")
)


@dataclass(frozen=True)
class Trial:
    flag: str
    exit_class: str
    timed_out: bool
    trace: str
    log_bounded: bool
    strict_return: bool | None = None
    strict_stage: str | None = None


def _digest(path: Path) -> bytes:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.digest()


def _validated_file(path: Path) -> None:
    if (not isinstance(path, Path) or path.is_symlink() or
            not path.is_file() or path.stat().st_size == 0):
        raise ValueError("private_input_contract")


def _safe_scratch(path: Path) -> None:
    if not isinstance(path, Path) or path.exists() or path.is_symlink():
        raise ValueError("private_scratch_exists")
    # Never allow original images, logs or traced function identities to be
    # staged inside a Git worktree, even as untracked scratch data.
    for parent in (path.parent, *path.parents):
        if (parent / ".git").exists():
            raise ValueError("private_scratch_inside_git")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise ValueError("private_scratch_parent")


def _validate_flags(env: Mapping[str, str], strict_stage: str | None = None) -> dict[str, str]:
    if (not isinstance(env, dict) or
            any(type(k) is not str or type(v) is not str for k, v in env.items()) or
            (env.get("NWII_TRACE") != "1" if strict_stage is None else
             env.get("NWII_TRACE", "0") != "0") or
            env.get("NWII_TRACE_CALLS") not in ("0", "1") or
            "NWII_TRACE_ONLY" in env or
            not any(k.startswith("UNDERCOVER_") for k in env)):
        raise ValueError("private_trace_environment")
    return dict(env)


STRICT_STAGES = frozenset(("v1421", "v1422"))
PROFILE_FLAGS = ("UNDERCOVER_V501_EXI_PROFILE", "UNDERCOVER_V518_SI_PROFILE")
LATER_FLAGS = ("UNDERCOVER_V1132_POSTALARM_RETURN",
               "UNDERCOVER_V1139_POSTALARM_HANDLER",
               "UNDERCOVER_V1145_POSTALARM_HANDLER_RETURN",
               "UNDERCOVER_V1151_HELD_EPILOGUE",
               "UNDERCOVER_V1158_HELD_DISPATCH",
               "UNDERCOVER_V1167_THIRD_ACK",
               "UNDERCOVER_V1175_ACK_HELPER",
               "UNDERCOVER_V1180_ACK_CALLBACK")


def _strict_profiles(flags, stage, inputs):
    # This control keeps the authenticated owner observer active while
    # comparing ordinary debug requests with scope capture disabled.
    if (flags.get("UNDERCOVER_V419_START") != "1" or
            flags.get("UNDERCOVER_V1118_POSTALARM_WIRELESS") != "1" or
            flags.get("UNDERCOVER_V1224_SRAM_EXPECT") != "wireless-zero" or
            flags.get("UNDERCOVER_V1123_POSTALARM_SUFFIX", "0") !=
                ("1" if stage == "v1422" else "0") or
            any(flags.get(k, "0") != "0" for k in LATER_FLAGS)):
        raise ValueError("private_strict_stage")
    profiles = []
    for key in PROFILE_FLAGS:
        value = flags.get(key)
        if not value:
            raise ValueError("private_profile_contract")
        path = Path(value)
        _validated_file(path)
        if not path.is_absolute() or path.stat().st_size > 65536:
            raise ValueError("private_profile_contract")
        profiles.append(path)
    if len({p.resolve() for p in (*inputs, *profiles)}) != len(inputs)+2:
        raise ValueError("private_input_alias")
    return tuple(profiles)


def _snapshot(paths):
    # Revalidate file shape as well as bytes: a same-content symlink
    # replacement must not count as an unchanged private input.
    for path in paths:
        _validated_file(path)
    return tuple(_digest(p) for p in paths)


def _strict_return(raw, rc, timed_out, mode, stage):
    from trace_calls import audit_view
    if mode == "0" and any(row.startswith(b"[CALL] ") for row in raw.splitlines()):
        # Debug OFF must not silently normalize unexpected debug output.
        return False
    if mode == "1":
        raw = audit_view(raw)
    if stage == "v1421":
        from windows_success_wireless_return_v1421 import inspect
    elif stage == "v1422":
        from windows_success_suffix_v1422 import inspect
    else:
        raise ValueError("private_strict_stage")
    return inspect(raw, rc, timed_out)[1]


def _exit_status(rc: int, timed_out: bool) -> str:
    if timed_out:
        return "timeout"
    if rc == 0:
        return "zero"
    if rc < 0 or rc >= 0xC0000000:
        return "exception"
    return "nonzero"


def compare(
    exe: Path, dol: Path, config: Path, scratch: Path,
    base_env: dict[str, str], *,
    runner: Callable = command,
    deadline_seconds: int = 20,
    order: tuple[str, str] = ("0", "1"),
    strict_stage: str | None = None,
) -> tuple[Trial, Trial]:
    """Two private launches using the exact same executable and DOL.

    The only environment deltas are the requested NWII_TRACE_CALLS mode
    and dedicated output/sandbox directory variables. Per-run config copies
    must match byte-for-byte; the executable and DOL are hashed before,
    between and after execution. Reports may be absent on crashes, and
    stdout files must never be published.
    """
    if (type(deadline_seconds) is not int or
            not 1 <= deadline_seconds <= 300 or not callable(runner)):
        raise ValueError("private_deadline")
    if (type(order) is not tuple or len(order) != 2 or
            set(order) != {"0", "1"} or
            any(type(v) is not str for v in order)):
        raise ValueError("private_flag_order")
    for path in (exe, dol, config):
        _validated_file(path)
    if config.stat().st_size > MAX_CONFIG:
        raise ValueError("private_config_size")
    if len({exe.resolve(), dol.resolve(), config.resolve()}) != 3:
        raise ValueError("private_input_alias")
    if strict_stage is not None and (type(strict_stage) is not str or strict_stage not in STRICT_STAGES):
        raise ValueError("private_strict_stage")
    flags = _validate_flags(base_env, strict_stage)
    _safe_scratch(scratch)
    inputs = (exe, dol, config)
    profiles = _strict_profiles(flags, strict_stage, inputs) if strict_stage is not None else ()
    immutable = (*inputs, *profiles)
    baseline = _snapshot(immutable)
    config_bytes = config.read_bytes()
    scratch.mkdir()
    results: dict[str, Trial] = {}

    for mode in order:
        if _snapshot(immutable) != baseline:
            raise ValueError("private_input_modified")
        launch = scratch / ("calls_" + mode)
        launch.mkdir()
        target_config = launch / "config.toml"
        target_config.write_bytes(config_bytes)
        if _digest(target_config) != baseline[2]:
            raise ValueError("private_config_mismatch")

        run_env = flags.copy()
        run_env.update(NWII_TRACE_CALLS=mode,
                       NWII_TRACE_OUT=str(launch),
                       USERPROFILE=str(launch),
                       HOME=str(launch))
        if (any(run_env[k] != flags[k]
                for k in flags.keys() - DIFFERING_ENV) or
                set(run_env.keys()) != set(flags.keys()) | {
                    "NWII_TRACE_OUT", "HOME", "USERPROFILE"
                }):
            raise ValueError("private_environment_delta")

        status: dict[str, bool] = {}
        rc = runner([exe, dol, target_config], launch / "private.log",
                    deadline_seconds, env=run_env, cwd=launch,
                    timeout_status=status)
        if (type(rc) is not int or type(status.get("expired")) is not bool):
            raise ValueError("private_runner_contract")
        if _snapshot(immutable) != baseline:
            raise ValueError("private_input_modified")
        if (_digest(target_config) != baseline[2] or
                not (launch / "private.log").is_file() or
                (launch / "private.log").is_symlink()):
            raise ValueError("private_launch_modified")

        log_bounded = (launch / "private.log").stat().st_size <= MAX_LOG
        trace = native_scope_trace_public(launch)
        if not re.fullmatch(r"NATIVE_SCOPE_TRACE status=(?:absent|invalid|ok).* boot_verified=0", trace):
            raise ValueError("private_trace_report")
        strict_return = None
        if strict_stage is not None and log_bounded:
            strict_return = _strict_return((launch / "private.log").read_bytes(),
                                           rc, status["expired"], mode, strict_stage)
        results[mode] = Trial(mode, _exit_status(rc, status["expired"]),
                              status["expired"], trace, log_bounded, strict_return, strict_stage)
    # The returned comparison is always 0,1 even if the second experiment
    # reverses launch order to check for warm-up and order dependencies.
    return results["0"], results["1"]


def public_summary(pair: tuple[Trial, Trial]) -> tuple[str, str, str]:
    """No guest addresses, DOL hashes, symbols, arguments or output paths."""
    if (type(pair) is not tuple or len(pair) != 2 or
            tuple(t.flag for t in pair) != ("0", "1") or
            any(type(t) is not Trial for t in pair)):
        raise ValueError("private_comparison_contract")
    ready = all(t.trace.startswith("NATIVE_SCOPE_TRACE status=ok ")
                and t.log_bounded and not t.timed_out for t in pair)
    header = ("NATIVE_FLAG_AB same_image=1 same_dol=1 same_config=1 "
              "fixed_timeout=1 trace_present=" + str(int(ready)) +
              " flag_only_except_sandbox=1 boot_verified=0")
    lines = []
    for trial in pair:
        kind = trial.exit_class
        if kind not in ("zero", "nonzero", "exception", "timeout"):
            raise ValueError("private_comparison_contract")
        # These summaries are independently checked by the existing bounded
        # report parser; no raw private trace content or function address.
        if not trial.trace.startswith("NATIVE_SCOPE_TRACE status="):
            raise ValueError("private_comparison_contract")
        lines.append("NATIVE_FLAG_AB_TRIAL calls=" + trial.flag +
                     " exit=" + kind + " log_bounded=" +
                     str(int(trial.log_bounded)) + " " + trial.trace)
    return header, *lines

def strict_public_summary(pair: tuple[Trial, Trial], stage: str) -> tuple[str, str, str]:
    """Report exact audit outcomes, not an original-execution attestation."""
    if (type(stage) is not str or stage not in STRICT_STAGES or
            type(pair) is not tuple or len(pair) != 2 or
            any(type(t) is not Trial for t in pair) or
            tuple(t.flag for t in pair) != ("0", "1") or
            any(t.strict_stage != stage for t in pair) or
            any(type(t.strict_return) is not bool and t.strict_return is not None
                for t in pair)):
        raise ValueError("private_strict_comparison_contract")
    header = ("NATIVE_STRICT_FLAG_AB stage=" + stage +
              " both_pass=" + str(int(all(t.strict_return is True for t in pair))) +
              " path_equivalence=0 boot_verified=0")
    rows = []
    for t in pair:
        if (t.exit_class not in ("zero", "nonzero", "exception", "timeout") or
                type(t.log_bounded) is not bool or type(t.timed_out) is not bool or
                (t.strict_return is True and
                 (t.exit_class != "zero" or not t.log_bounded or t.timed_out))):
            raise ValueError("private_strict_comparison_contract")
        status = ("unavailable" if t.strict_return is None else
                  "passed" if t.strict_return else "refused")
        rows.append("NATIVE_STRICT_FLAG_TRIAL calls=" + t.flag + " exit=" +
                    t.exit_class + " audit=" + status + " boot_verified=0")
    return header, *rows


@dataclass(frozen=True)
class ConfirmedComparison:
    first: tuple[Trial, Trial]
    repeat: tuple[Trial, Trial] | None
    divergent: bool
    comparable: bool
    reproduced: bool


def _observation(trial: Trial) -> tuple[str, bool, str, bool]:
    """Only the redacted categories, not private log bytes or addresses."""
    return trial.exit_class, trial.timed_out, trial.trace, trial.log_bounded


def _report_ready(trials: tuple[Trial, Trial]) -> bool:
    return all(
        t.trace.startswith("NATIVE_SCOPE_TRACE status=ok ")
        and t.log_bounded and not t.timed_out
        for t in trials
    )


def compare_with_confirmation(
    exe: Path, dol: Path, config: Path, scratch: Path,
    base_env: dict[str, str], *,
    runner: Callable = command,
    deadline_seconds: int = 20,
) -> ConfirmedComparison:
    """AB first; repeat divergent results as BA on the same immutable inputs.

    This excludes a one-off run difference and tests whether observed
    differences persist after reversing launch order. Matching redacted
    categories/counters do NOT establish identical guest instruction paths
    or prove the debug-call flag caused a difference.
    """
    _safe_scratch(scratch)
    scratch.mkdir()
    first = compare(exe, dol, config, scratch / "first", base_env,
                    runner=runner, deadline_seconds=deadline_seconds)
    divergent = _observation(first[0]) != _observation(first[1])
    repeat = None
    if divergent:
        repeat = compare(exe, dol, config, scratch / "reverse", base_env,
                         runner=runner, deadline_seconds=deadline_seconds,
                         order=("1", "0"))
    comparable = (_report_ready(first) and
                  (repeat is None or _report_ready(repeat)))
    reproduced = bool(
        comparable and repeat is not None
        and _observation(first[0]) == _observation(repeat[0])
        and _observation(first[1]) == _observation(repeat[1])
    )
    return ConfirmedComparison(first, repeat, divergent, comparable, reproduced)


def confirmation_public_summary(result: ConfirmedComparison) -> tuple[str, ...]:
    """Redacted A/B/BA result only. Never infer causal proof or boot."""
    if type(result) is not ConfirmedComparison:
        raise ValueError("private_confirmation_contract")
    first = public_summary(result.first)
    repeat = public_summary(result.repeat) if result.repeat is not None else ()
    header = (
        "NATIVE_FLAG_CONFIRM same_image=1 first_order=AB "
        "repeat_order=" + ("BA" if result.repeat is not None else "none") +
        " divergent=" + str(int(result.divergent)) +
        " comparable=" + str(int(result.comparable)) +
        " reproduced=" + str(int(result.reproduced)) +
        " causal_proof=0 boot_verified=0"
    )
    # The complete private reports still reside ONLY in owner scratch.
    return (header, *first, *repeat)
