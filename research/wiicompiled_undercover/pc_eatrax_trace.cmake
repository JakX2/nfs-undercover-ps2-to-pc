# Read-only diagnostics and a separate explicit opt-in shared playlist experiment in RX9E69.
# Applied last so previously generated source owners are retained.
if(UC_PC_HOST)
    function(_uc_eatrax_patch address digest anchor added)
        get_target_property(sources recomp SOURCES)
        set(owner "")
        set(start "void f_${address}(PPCContext& c) {")
        foreach(src IN LISTS sources)
            get_filename_component(name "${src}" NAME)
            if(NOT name MATCHES "^(recomp_[0-9]+|uc_[A-Za-z0-9_]+)[.]cpp$")
                continue()
            endif()
            if(IS_ABSOLUTE "${src}")
                set(path "${src}")
            else()
                set(path "${CMAKE_CURRENT_SOURCE_DIR}/${src}")
            endif()
            file(READ "${path}" candidate)
            string(REPLACE "\r\n" "\n" candidate "${candidate}")
            string(FIND "${candidate}" "${start}" pos)
            if(pos LESS 0)
                continue()
            endif()
            string(FIND "${candidate}" "${start}" last REVERSE)
            if(NOT owner STREQUAL "" OR NOT pos EQUAL last)
                message(FATAL_ERROR "Duplicate EA Trax owner ${address}")
            endif()
            set(owner "${src}")
            set(source "${candidate}")
        endforeach()
        if(owner STREQUAL "")
            message(FATAL_ERROR "Missing EA Trax owner ${address}")
        endif()
        string(FIND "${source}" "${start}" pos)
        string(SUBSTRING "${source}" ${pos} -1 tail)
        string(FIND "${tail}" "\n}\n" end)
        if(end LESS 0)
            message(FATAL_ERROR "EA Trax boundary missing ${address}")
        endif()
        math(EXPR length "${end}+2")
        string(SUBSTRING "${tail}" 0 ${length} fn)
        string(SHA256 actual "${fn}")
        if(NOT actual STREQUAL digest)
            message(FATAL_ERROR "EA Trax fingerprint mismatch ${address}; use pinned --no-comments build")
        endif()
        string(FIND "${fn}" "${anchor}" first)
        string(FIND "${fn}" "${anchor}" last REVERSE)
        if(first LESS 0 OR NOT first EQUAL last)
            message(FATAL_ERROR "EA Trax anchor mismatch ${address}")
        endif()
        string(REPLACE "${anchor}" "${added}\n${anchor}" patched "${fn}")
        string(REPLACE "${fn}" "${patched}" source "${source}")
        string(PREPEND source "#include \"pc_eatrax_trace.h\"\n#include \"pc_eatrax_unified.h\"\n")
        set(output "${CMAKE_CURRENT_BINARY_DIR}/uc_eatrax_${address}.cpp")
        file(CONFIGURE OUTPUT "${output}" CONTENT "${source}" @ONLY)
        list(REMOVE_ITEM sources "${owner}")
        set_property(TARGET recomp PROPERTY SOURCES "${sources}")
        target_sources(recomp PRIVATE "${output}")
        target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_FUNCTION_LIST_DIR}")
    endfunction()
    _uc_eatrax_patch(8014BB24 a848055823e2c2245814adf1b00df1dd21acc71d04ed1fc39ddba52a2e9a6a6b
        [=[    st32((c.r[3] + 0x4u), c.r[4]);]=]
        [=[    if (uc_eatrax_trace_enabled()) uc_eatrax_trace<UcEATraxTrace::Init>(c.r[30],c.r[4],c.r[0],ld32(c.r[3]+0x14u));
    if (uc_eatrax_trace_enabled()) uc_eatrax_playlist(c.r[31],ld32(c.r[13]+0xFFFF84ECu),ld32(c.r[1]+0x24u),ld32(c.r[1]+8u),
        [](uint32_t a){return ld32(a);},[](uint32_t a){return ld8(a);});
    if (uc_eatrax_unified::enabled()) {
        UcEATraxPlaylist snapshot;
        const uint32_t first=c.r[4], second=c.r[0];
        uc_eatrax_unified::Decision decision{uc_eatrax_unified::Result::invalid,0};
        const uint32_t mode=ld32(c.r[1]+8u);
        if (mode==0) decision={uc_eatrax_unified::Result::gated,0};
        else if (uc_eatrax_read_playlist(c.r[31],ld32(c.r[13]+0xFFFF84ECu),
            [](uint32_t a){return ld32(a);},[](uint32_t a){return ld8(a);},snapshot)) {
            decision=uc_eatrax_unified::apply(c.r[3],mode,snapshot.states,first,second,
                [](uint32_t a){return ld32(a);},[](uint32_t a,uint32_t v){st32(a,v);});
        }
        if (decision.result==uc_eatrax_unified::Result::applied) {
            c.r[4]=decision.mask; c.r[0]=decision.mask;
        }
        uc_eatrax_unified::report(decision,first,second);
    }]=])
    _uc_eatrax_patch(8014DE4C 5a7cbfe9d7dcc5abcc2173b2f97a65a875ad28444354303da4f6a34fb1ae6f0f
        [=[    { f_804A9D08(c); return; }]=]
        [=[    uc_eatrax_trace<UcEATraxTrace::Class>(c.r[5],c.r[4],c.r[3],c.r[0]);]=])
    _uc_eatrax_patch(8014B444 6819bbf2db96fe6f3f3591b302034dc94a2d9f8590899c1ce4676e64b2434245
        [=[    st32((c.r[27] + 0x294u), c.r[31]);]=]
        [=[    if (uc_eatrax_trace_enabled()) uc_eatrax_trace<UcEATraxTrace::Licensed>(c.r[28],c.r[31],c.r[4],ld32(c.r[27]+0x2D4u));]=])
    _uc_eatrax_patch(8014D848 be65b0aeb5096028e0f5abcca675a7cce06b2ae5b1e7b8396450329d0df9d773
        [=[    c.lr = 0x8014D934u; f_800C0C6C(c);]=]
        [=[    if (uc_eatrax_trace_enabled()) uc_eatrax_trace<UcEATraxTrace::Chyron>(c.r[5],c.r[30],ld32(c.r[29]+0x2D4u),ld32(c.r[29]+0x294u));]=])
    _uc_eatrax_patch(8014D670 f6319aef97685008171e9d09276a5316642b38ed08c91f7e4ad006be36bc679e
        [=[    c.r[0] = ld32((c.r[1] + 0x24u));]=]
        [=[    if (uc_eatrax_trace_enabled() && !(c.r[30]&3u) && uc_eatrax_ram(c.r[30],0x2D8u)) {
        const uint32_t bank=ld32(c.r[30]+0x2D4u);
        if (bank<=1) {
            const uint32_t base=0x8062AA78u+bank*0x18u;
            uc_eatrax_trace<UcEATraxTrace::Selector>(bank,ld32(base+0x10u),ld32(base+4u),c.r[3]);
        }
    }]=])
    message(STATUS "UC_PC_HOST: opt-in EA Trax trace (UC_PC_EATRAX_TRACE=1)")
endif()
