# RX9E69: retain only the optional shared playlist policy. Diagnostic hooks retired.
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
        string(PREPEND source "#include \"pc_eatrax_playlist.h\"\n#include \"pc_eatrax_unified.h\"\n")
        set(output "${CMAKE_CURRENT_BINARY_DIR}/uc_eatrax_${address}.cpp")
        file(CONFIGURE OUTPUT "${output}" CONTENT "${source}" @ONLY)
        list(REMOVE_ITEM sources "${owner}")
        set_property(TARGET recomp PROPERTY SOURCES "${sources}")
        target_sources(recomp PRIVATE "${output}")
        target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_FUNCTION_LIST_DIR}")
    endfunction()
    _uc_eatrax_patch(8014BB24 a848055823e2c2245814adf1b00df1dd21acc71d04ed1fc39ddba52a2e9a6a6b
        [=[    st32((c.r[3] + 0x4u), c.r[4]);]=]
        [=[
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
    }]=])
    message(STATUS "UC_PC_HOST: optional unified EA Trax playlist (UC_PC_EATRAX_UNIFIED=1)")
endif()
