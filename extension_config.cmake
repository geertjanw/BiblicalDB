# This file is included by DuckDB's build system. It specifies which extension to load

# Extension from this repo
duckdb_extension_load(biblicaldb
    SOURCE_DIR ${CMAKE_CURRENT_LIST_DIR}
    LOAD_TESTS
)

# Build it into the DuckDB shell as well, so that it does not need to be loaded there
duckdb_extension_statically_link(biblicaldb)

# Like the regular shell, support autocomplete
duckdb_extension_load(autocomplete)
duckdb_extension_statically_link(autocomplete)

# Let the shell colour the words of the active dialect, and end a statement on AMEN. The patch is applied to the
# duckdb folder. A copy is kept there, so that a newer version of the patch can replace it.
set(BIBLICALDB_PATCH "${CMAKE_CURRENT_LIST_DIR}/patches/shell.patch")
set(BIBLICALDB_APPLIED_PATCH "${CMAKE_CURRENT_LIST_DIR}/patches/.applied.patch")
find_package(Git QUIET)
function(biblicaldb_git_apply RESULT)
    execute_process(
        COMMAND ${GIT_EXECUTABLE} apply --ignore-whitespace ${ARGN}
        WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
        RESULT_VARIABLE STATUS
        OUTPUT_QUIET ERROR_QUIET
    )
    if(STATUS EQUAL 0)
        set(${RESULT} TRUE PARENT_SCOPE)
    else()
        set(${RESULT} FALSE PARENT_SCOPE)
    endif()
endfunction()
if(GIT_FOUND)
    biblicaldb_git_apply(BIBLICALDB_PATCH_PRESENT --reverse --check "${BIBLICALDB_PATCH}")
    if(NOT BIBLICALDB_PATCH_PRESENT)
        if(EXISTS "${BIBLICALDB_APPLIED_PATCH}")
            biblicaldb_git_apply(BIBLICALDB_OLD_PATCH_REMOVED --reverse "${BIBLICALDB_APPLIED_PATCH}")
        endif()
        biblicaldb_git_apply(BIBLICALDB_PATCH_PRESENT "${BIBLICALDB_PATCH}")
    endif()
    if(BIBLICALDB_PATCH_PRESENT)
        configure_file("${BIBLICALDB_PATCH}" "${BIBLICALDB_APPLIED_PATCH}" COPYONLY)
    else()
        message(WARNING "Could not apply ${BIBLICALDB_PATCH}, so the shell will lack its support for Biblical. "
                        "To start afresh, run: git -C duckdb checkout . && git -C duckdb clean -fd tools/shell")
    endif()
endif()
