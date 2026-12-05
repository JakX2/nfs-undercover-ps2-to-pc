# Opt-in, development-only. Generated game code remains in the private build.
option(UC_PC_CAR_LOD_RESEARCH "Build experimental vehicle LOD probe" OFF)
if(NOT UC_PC_CAR_LOD_RESEARCH)
    return()
endif()
if(NOT UC_PC_HOST)
    message(FATAL_ERROR "UC_PC_CAR_LOD_RESEARCH requires UC_PC_HOST")
endif()
function(uc_lod_patch addr digest label injection)
    get_target_property(sources recomp SOURCES)
    set(owner "")
    set(start "void f_${addr}(PPCContext& c) {")
    foreach(src IN LISTS sources)
        get_filename_component(name "${src}" NAME)
        if(NOT name MATCHES "^(recomp_[0-9]+|uc_pc_[A-Za-z0-9_]+)[.]cpp$")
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
        if(NOT owner STREQUAL "")
            message(FATAL_ERROR "Duplicate vehicle LOD function ${addr}")
        endif()
        set(owner "${src}")
        set(source "${candidate}")
    endforeach()
    if(owner STREQUAL "")
        message(FATAL_ERROR "Missing vehicle LOD function ${addr}")
    endif()
    string(FIND "${source}" "${start}" pos)
    string(SUBSTRING "${source}" ${pos} -1 tail)
    string(FIND "${tail}" "\n}\n" end)
    if(end LESS 0)
        message(FATAL_ERROR "Vehicle LOD function boundary missing")
    endif()
    math(EXPR length "${end}+2")
    string(SUBSTRING "${tail}" 0 ${length} fn)
    string(SHA256 actual "${fn}")
    if(NOT actual STREQUAL digest)
        message(FATAL_ERROR "Vehicle LOD function ${addr} fingerprint mismatch; use pinned --no-comments build")
    endif()
    string(FIND "${fn}" "\n${label}:\n" first)
    string(FIND "${fn}" "\n${label}:\n" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Vehicle LOD anchor ${label} mismatch")
    endif()
    string(REPLACE "\n${label}:\n" "\n${label}:\n${injection}\n" patched "${fn}")
    if(addr STREQUAL "803D3F14")
        # Only the min==2 comparison used to select the original traffic threshold table.
        set(threshold [=[    c.r[0] = ld32((c.r[29] + 0x6CCCu));
    cr_cmp_s(c, 0, (int32_t)c.r[0], (int32_t)0x2u);
    { if (!c.cr[2]) { goto L_803D44A4; } }]=])
        string(FIND "${patched}" "${threshold}" tf)
        string(FIND "${patched}" "${threshold}" tl REVERSE)
        if(tf LESS 0 OR NOT tf EQUAL tl)
            message(FATAL_ERROR "Traffic LOD threshold anchor mismatch")
        endif()
        string(REPLACE "${threshold}" [=[    c.r[0] = ld32((c.r[29] + 0x6CCCu));
    if (uc_car_lod::widened_traffic(uc_car_lod::mode(),c.r[29],[](uint32_t a){return ld32(a);})) c.r[0]=2;
    cr_cmp_s(c, 0, (int32_t)c.r[0], (int32_t)0x2u);
    { if (!c.cr[2]) { goto L_803D44A4; } }]=] patched "${patched}")
        # Eight direct reads of the original minimum in the fingerprinted Render:
        # threshold/index choice, wheel setup, both rear substitutions and auxiliary base.
        # Fail closed if the generated instruction count differs from the pinned DOL.
        foreach(reg IN ITEMS 0 3 4)
            if(reg EQUAL 0)
                set(expected 2)
            elseif(reg EQUAL 3)
                set(expected 5)
            else()
                set(expected 1)
            endif()
            set(old "c.r[${reg}] = ld32((c.r[29] + 0x6CCCu));")
            string(REPLACE "${old}" "" without "${patched}")
            string(LENGTH "${patched}" before_len)
            string(LENGTH "${without}" after_len)
            string(LENGTH "${old}" anchor_len)
            math(EXPR removed "${before_len}-${after_len}")
            math(EXPR expected_bytes "${expected}*${anchor_len}")
            if(NOT removed EQUAL expected_bytes)
                message(FATAL_ERROR "AI B pilot Render minimum read count mismatch for r${reg}")
            endif()
            string(REPLACE "${old}" "c.r[${reg}] = uc_car_lod::render_min(uc_car_lod::mode(),c.r[29],[](uint32_t a){return ld32(a);});" patched "${patched}")
        endforeach()
    endif()
    string(REPLACE "${fn}" "${patched}" source "${source}")
    string(PREPEND source "#include \"pc_car_lod.h\"\n")
    set(output "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_car_lod_${addr}.cpp")
    file(CONFIGURE OUTPUT "${output}" CONTENT "${source}" @ONLY)
    list(REMOVE_ITEM sources "${owner}")
    set_property(TARGET recomp PROPERTY SOURCES "${sources}")
    target_sources(recomp PRIVATE "${output}")
endfunction()
uc_lod_patch(803E33E0 1a2f53698c411dec78122aee3a876932a9b418ded18ca4ad8c74f48e7169cd3d L_803E364C [=[    uc_car_lod::expand(uc_car_lod::mode(),c.r[3],c.r[31],
        [](uint32_t a){return ld32(a);},[](uint32_t a,uint32_t v){st32(a,v);});]=])
uc_lod_patch(803D3F14 13574da4a4080b2ea000b69642112c85311ba1d98b867c705f18f00dc4fb5926 L_803D4570 [=[    {
    const auto uc_lod_mode=uc_car_lod::mode();
    if (uc_lod_mode!=uc_car_lod::Mode::original || uc_car_lod::ai_trace_enabled()) {
        const uint32_t tire=ld32(c.r[1]+0xAC4u);
        if (uc_car_lod::ai_trace_enabled())
            uc_car_lod::trace_ai(c.r[29],c.r[22],tire,[](uint32_t a){return ld32(a);});
        if (uc_lod_mode!=uc_car_lod::Mode::original) {
            const auto sel=uc_car_lod::select(uc_lod_mode,c.r[29],c.r[22],tire,
                [](uint32_t a){return ld32(a);},c.r[5],c.r[6],
                ld32(c.r[13]+0xFFFFB3F4u),ld32(c.r[13]+0xFFFFB3F8u));
            c.r[22]=sel.body;
            if (sel.tire!=tire) st32(c.r[1]+0xAC4u,sel.tire);
        }
    }
    }]=])
target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
message(STATUS "UC_PC_CAR_LOD_RESEARCH: player/traffic range probe, original by default")
