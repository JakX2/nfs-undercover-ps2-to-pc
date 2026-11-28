#!/usr/bin/env python3
"""Preserve single-instruction unconditional thunks to explicit native roots.

Do not split real internal branches, computed switch destinations, or
conservative data-pointer roots. No game-specific addresses are embedded.
"""
import argparse
from pathlib import Path
FILE=Path("nWiiAnalyzer/src/analyzer.cpp")
OLD_ROOTS="  std::set<uint32_t> known_functions;\n"
NEW_ROOTS="""  std::set<uint32_t> known_functions;
  const std::set<uint32_t> explicit_roots(additional_roots.begin(),
                                          additional_roots.end());
"""
OLD_BRANCH="""        } else if (inst.is_unconditional_branch()) {
          uint32_t target = inst.branch_target(current_pc);
          if (target != 0) {"""
NEW_BRANCH="""        } else if (inst.is_unconditional_branch()) {
          uint32_t target = inst.branch_target(current_pc);
          // A standalone tail thunk to an independently identified entry
          // must not absorb that entry's body or change its own start PC.
          if (current_pc == func_start && target != func_start &&
              explicit_roots.count(target) && known_functions.count(target))
            break;
          if (target != 0) {"""
# V76 refines the exact V71 predicate. Accept its complete installed form
# when the earlier V71 step is replayed on an already-upgraded NWii tree.
# Partial or altered analyzers still fail closed.
V71_TAIL="          if (current_pc == func_start && target != func_start &&\n              explicit_roots.count(target) && known_functions.count(target))\n            break;"
V76_TAIL="          if (target != func_start && explicit_roots.count(target) &&\n              known_functions.count(target) &&\n              (current_pc == func_start ||\n               (explicit_roots.count(func_start) && target < func_start)))\n            break;"
V76_BRANCH=NEW_BRANCH.replace(V71_TAIL,V76_TAIL)
assert V76_BRANCH != NEW_BRANCH

def rewrite(source):
    pairs=((OLD_ROOTS,NEW_ROOTS),(OLD_BRANCH,NEW_BRANCH))
    if all(source.count(new)==1 for old,new in pairs):return source
    if (source.count(NEW_ROOTS)==1 and source.count(V76_BRANCH)==1 and
            source.count(NEW_BRANCH)==0):
        return source
    if any(source.count(old)!=1 or new in source for old,new in pairs):
        raise ValueError("unexpected explicit-root analyzer layout")
    for old,new in pairs:source=source.replace(old,new)
    return source
def disable_automatic_hle(source):
    old="func.hle_hook_name = scanner.match(opcodes);"
    new="func.hle_hook_name.clear(); // strict native-only lane"
    if source.count(new)==1 and old not in source:return source
    if source.count(old)!=1:raise ValueError("unexpected automatic HLE signature selection layout")
    return source.replace(old,new)
def apply(root,strict_native=False):
    path=root/FILE
    source=path.read_text();new=rewrite(source)
    if strict_native:new=disable_automatic_hle(new)
    if new!=source:path.write_text(new)
    return new!=source
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);p.add_argument("--strict-native",action="store_true");a=p.parse_args()
    print("PASS: explicit-root tail thunk analyzer patch",apply(a.root,a.strict_native))
