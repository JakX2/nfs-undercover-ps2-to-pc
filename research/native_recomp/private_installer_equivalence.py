#!/usr/bin/env python3
"""Private same-stage output comparison, before native compilation.

The existing V1462 installer runs twice from identical staged inputs.
Only the three newly optimized ownership lookups differ. No original
paths, hashes, addresses, bytes or generated files are published.
A mismatch aborts the caller; the owner workflow cleans its scratch.
"""
from contextlib import contextmanager
import hashlib
import re
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory

from generated_owner_index_v1421 import GeneratedRootIndex
from prepare_v709_os_leaves import owns_root, entry_count
import prepare_v1161_held_dispatch as dispatcher
import prepare_v1169_third_ack as third_ack
import prepare_v1176_ack_helper as helper

MODULES=(dispatcher,third_ack,helper)
MAX_FILES=30000
MAX_BYTES=8*1024**3
TREE='private installer comparison tree'
BASELINE='private installer comparison baseline'
MISMATCH='private installer comparison mismatch'
ROUTE='private installer comparison route'


class LegacyOwners:
    """The pre-refactor per-root query, restricted to the three new stages."""
    def __init__(self,sources,required,*,stage):
        if stage not in ('held dispatcher','third ACK','ACK helper'):
            raise ValueError(ROUTE)
        self.sources=sources
        self.stage=stage

    def owner(self,address):
        hits=[p for p,s in self.sources.items() if owns_root(s,address)]
        if len(hits)!=1 or sum(entry_count(s,address) for s in self.sources.values())!=1:
            raise ValueError(self.stage+' owner')
        return hits[0]


@contextmanager
def legacy_lookup():
    # Process-local and only within the serialized installer invocation.
    # Leave all other already-integrated installer optimizations active.
    if any(m.GeneratedRootIndex is not GeneratedRootIndex for m in MODULES):
        raise ValueError(ROUTE)
    try:
        for m in MODULES:m.GeneratedRootIndex=LegacyOwners
        yield
    finally:
        for m in MODULES:m.GeneratedRootIndex=GeneratedRootIndex


def shape(path):
    info=path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0):
        raise ValueError(TREE)
    return info


def manifest(root):
    """Hash every regular file and record directories, with bounded traversal."""
    if not isinstance(root,Path) or not stat.S_ISDIR(shape(root).st_mode):
        raise ValueError(TREE)
    rows={}
    total=0
    pending=[root]
    while pending:
        parent=pending.pop()
        for path in sorted(parent.iterdir()):
            key=path.relative_to(root).as_posix()
            info=shape(path)
            if len(rows)>=MAX_FILES:raise ValueError(TREE)
            if stat.S_ISDIR(info.st_mode):
                rows[key]=('directory',)
                pending.append(path)
                continue
            if not stat.S_ISREG(info.st_mode):raise ValueError(TREE)
            total+=info.st_size
            if total>MAX_BYTES:raise ValueError(TREE)
            digest=hashlib.sha256()
            seen=0
            with path.open('rb') as stream:
                for block in iter(lambda:stream.read(1024*1024),b''):
                    seen+=len(block)
                    if seen>info.st_size:raise ValueError(TREE)
                    digest.update(block)
            if seen!=info.st_size or shape(path).st_size!=seen:
                raise ValueError(TREE)
            rows[key]=('file',seen,digest.digest())
    if not rows:raise ValueError(TREE)
    return rows


def compare(dol,elf,root,host,install):
    if type(dol) is not bytes or type(elf) is not bytes or not callable(install):
        raise ValueError(ROUTE)
    if not isinstance(root,Path) or not root.is_absolute():
        raise ValueError(TREE)
    # The generated tree and temporary comparison must remain outside
    # tracked/untracked Git worktrees. No cache or archive is created.
    for parent in (root,*root.parents):
        if not stat.S_ISDIR(shape(parent).st_mode) or (parent/'.git').exists():
            raise ValueError(TREE)
    before=manifest(root)
    with TemporaryDirectory(prefix='private-index-comparison-',dir=root.parent) as tmp:
        legacy=Path(tmp)/'legacy'
        shutil.copytree(root,legacy,symlinks=True)
        if manifest(legacy)!=before or manifest(root)!=before:
            raise ValueError(BASELINE)
        with legacy_lookup():
            install(dol,elf,legacy,host)
        expected=manifest(legacy)
        if manifest(root)!=before or expected==before:
            raise ValueError(BASELINE)
        install(dol,elf,root,host)
        actual=manifest(root)
        if actual!=expected:
            print('NATIVE_INSTALLER_EQUIVALENCE stage=v1462 equal=0 compared_files=0 boot_verified=0',flush=True)
            raise ValueError(MISMATCH)
        files=sum(row[0]=='file' for row in actual.values())
    print(f'NATIVE_INSTALLER_EQUIVALENCE stage=v1462 equal=1 compared_files={files} boot_verified=0',flush=True)


def public_row(log):
    """Read only one exact successful comparison row from private stage log."""
    if not isinstance(log,Path):
        raise ValueError(ROUTE)
    info=shape(log)
    if not stat.S_ISREG(info.st_mode) or info.st_size>8*1024*1024:
        raise ValueError(ROUTE)
    rows=[row for row in log.read_bytes().splitlines()
          if row.startswith(b'NATIVE_INSTALLER_EQUIVALENCE')]
    if len(rows)!=1:
        raise ValueError(ROUTE)
    match=re.fullmatch(rb'NATIVE_INSTALLER_EQUIVALENCE stage=v1462 equal=1 compared_files=([1-9][0-9]{0,4}) boot_verified=0',rows[0])
    if not match or int(match.group(1))>MAX_FILES:
        raise ValueError(ROUTE)
    return rows[0].decode('ascii')
