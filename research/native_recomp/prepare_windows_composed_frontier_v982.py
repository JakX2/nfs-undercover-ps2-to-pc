#!/usr/bin/env python3
"""Stage a synthetic V981-enabled genuine V958 SI C++ header for MSVC.

Compiles the complete V975/V981 guarded runtime source, but neither loads
nor translates Wii game code. Runtime flags remain off for the new frontier.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from prepare_windows_composed_time_v976 import stage as stage_time, HERE, SWITCH

FRONTIER='#define UNDERCOVER_V981_PRIVATE_FRONTIER 1\n'
GEOMETRY="""namespace undercover::wii::v958 {
inline constexpr uint32_t transfer_call=0x8000400cu;
inline constexpr uint32_t transfer_branch=0x48000001u;
inline constexpr uint32_t transfer_callback=0x80005000u;
inline constexpr uint32_t transfer_data=0x80001000u,transfer_slots=0x80002000u;
}
"""

ARG_PROBE=r'''
    if(mode=="frontier-arguments"){
        // Synthetic Wii-memory layout. The production V981 argument reader
        // is not modified: test the actual big-endian byte-load and all
        // four independent admission checks before original call execution.
        constexpr uint32_t Data=0x80001000u, Slots=0x80002000u;
        constexpr uint32_t Ptr=0x80006000u, Callback=0x80005000u;
        Cpu q;
        for(unsigned i=0;i<5u;++i)q.mmu.words[Data+4u*i]=0u;
        q.mmu.words[Data]=0xffffffffu;
        for(unsigned i=0;i<32u;++i)q.mmu.words[Slots+4u*i]=0u;
        q.mmu.words[Ptr]=0u;
        q.mmu.words[Ptr+4u]=0u;
        q.mmu.words[Callback]=0x60000000u;
        q.gpr[3]=0u; q.gpr[4]=Ptr; q.gpr[5]=1u;
        q.gpr[6]=Ptr+4u; q.gpr[7]=3u; q.gpr[8]=Callback;
        q.gpr[9]=0u; q.gpr[10]=0u;
        for(unsigned i=0;i<8u;++i)q.mmu.words[Slots+4u*i]=q.gpr[3u+i];
        const auto good=inspect_si_transfer_arguments(q,Data,Slots,Callback);
        need(good.admitted()&&good.type&&good.idle&&good.queue_match&&
             good.callback_known&&good.slot_kind==1u&&
             good.argument_time_zero&&good.queued_time_zero&&
             good.mismatch_mask==0u);
        q.mmu.words[Slots+8u]^=1u;
        const auto mismatch=inspect_si_transfer_arguments(q,Data,Slots,Callback);
        need(!mismatch.admitted()&&mismatch.type&&mismatch.idle&&
             !mismatch.queue_match&&mismatch.callback_known&&
             mismatch.mismatch_mask==4u);
        q.mmu.words[Slots+8u]^=1u;
        q.mmu.words[Ptr]=0x01000000u;
        const auto wrong_byte=inspect_si_transfer_arguments(q,Data,Slots,Callback);
        need(q.mmu.read8(Ptr)==1u&&!wrong_byte.admitted()&&
             !wrong_byte.type&&wrong_byte.queue_match);
        q.mmu.words[Ptr]=0u;
        q.mmu.words.erase(Callback);
        const auto no_callback=inspect_si_transfer_arguments(q,Data,Slots,Callback);
        need(!no_callback.admitted()&&!no_callback.callback_known);
        q.gpr[3]=4u;
        const auto bad_channel=inspect_si_transfer_arguments(q,Data,Slots,Callback);
        need(!bad_channel.admitted()&&bad_channel.channel==4u);
        std::cout<<"V982_TRANSFER_ARGS valid=1 queue_refused=1 byte_refused=1 callback_refused=1 channel_refused=1 original_execution=0"<<std::endl;
        return 0;
    }
'''

GATE_PROBE=r'''
    if(mode=="frontier-missing-time"||mode=="frontier-missing-post"){
        const bool time_missing=mode=="frontier-missing-time";
        need(v958::frontier_enabled());
        need(time_missing?(!v958::time_enabled()&&v958::post_enabled()):
                          (v958::time_enabled()&&!v958::post_enabled()));
        // Reject prior to the first original second-ACK handler hook.
        // No synthetic substitute frame, instruction tick or handoff.
        need(!v958::start(c,frame));
        need(!v958::active()&&!v958::frame);
        std::cout<<"V982_FRONTIER_REFUSAL missing_time="<<time_missing
                 <<" missing_post="<<!time_missing
                 <<" no_handler_start=1 original_execution=0"<<std::endl;
        return 0;
    }
'''

def stage(dest:Path,host:Path=HERE)->int:
    count=stage_time(dest,host)
    p=dest/'v958_private_second_ack.h'
    args=dest/'wii_si_transfer_arguments_v981.h'
    public=host/'wii_si_transfer_arguments_v981.h'
    if (p.is_symlink() or not p.is_file() or
            args.is_symlink() or not args.is_file() or
            public.is_symlink() or not public.is_file() or
            args.read_bytes()!=public.read_bytes()):
        raise ValueError('V982 original-free frontier header identity')
    old=p.read_text(encoding='utf-8')
    if (old.count(SWITCH)!=1 or FRONTIER in old or
            old.count('inline constexpr std::array<AckCallSpan,7> time_spans')!=1 or
            old.count('inline constexpr std::array<AckCallEdge,7> time_edges')!=1):
        raise ValueError('V982 V975 predecessor source')
    p.write_text(old.replace(SWITCH,SWITCH+FRONTIER,1)+GEOMETRY,encoding='utf-8')
    # The synthetic V964 Mmu predates the V981 guest byte-load. Provide
    # only the missing interface in the test CPU, preserving big-endian Wii
    # byte ordering. Never patch the production NWii runtime or the V981
    # transfer-argument implementation to accommodate a synthetic fixture.
    probe=dest/'probe.cpp'
    if probe.is_symlink() or not probe.is_file():
        raise ValueError('V982 synthetic guest memory fixture')
    code=probe.read_text(encoding='utf-8')
    anchor='    uint32_t read32(uint32_t a){return words.at(a);}\n'
    if code.count(anchor)!=1 or 'uint8_t read8(' in code:
        raise ValueError('V982 synthetic guest memory fixture')
    code=code.replace(anchor,anchor+
        '    uint8_t read8(uint32_t a){const uint32_t w=read32(a&~3u);'
        'return uint8_t(w>>((3u-(a&3u))*8u));}\n')
    anchor='    need(v958::enabled()&&!v958::active());\n'
    if code.count(anchor)!=1 or 'V982_TRANSFER_ARGS' in code:
        raise ValueError('V982 synthetic transfer argument fixture')
    code=code.replace(anchor,ARG_PROBE+anchor,1)
    anchor='    need(v958::start(c,frame)&&SiBinding::handoff_second_ack(cause,mask,tick));\n'
    if code.count(anchor)!=1 or 'V982_FRONTIER_REFUSAL' in code:
        raise ValueError('V982 synthetic frontier enable fixture')
    code=code.replace(anchor,GATE_PROBE+anchor,1)
    probe.write_text(code,encoding='utf-8')
    return count

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    a=p.parse_args()
    try:
        count=stage(a.destination)
    except (OSError,ValueError,UnicodeError):
        print('V982_MSVC_FRONTIER_SOURCE staged=0 original_execution=0')
        return 1
    print(f'V982_MSVC_FRONTIER_SOURCE staged=1 headers={count} synthetic=1 original_execution=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
