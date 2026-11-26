# Apply to the same pinned core used by the plugin and ParaNAM playback library.
set(FILMA2_PATCH "${CMAKE_CURRENT_LIST_DIR}/core-filma2.patch")
execute_process(
  COMMAND git -C "${NAM_CORE_DIR}" apply --reverse --check "${FILMA2_PATCH}"
  RESULT_VARIABLE FILMA2_APPLIED OUTPUT_QUIET ERROR_QUIET)
if(NOT FILMA2_APPLIED EQUAL 0)
  execute_process(
    COMMAND git -C "${NAM_CORE_DIR}" apply "${FILMA2_PATCH}"
    RESULT_VARIABLE FILMA2_RESULT ERROR_VARIABLE FILMA2_ERROR)
  if(NOT FILMA2_RESULT EQUAL 0)
    message(FATAL_ERROR "Could not apply FiLMA2 core patch: ${FILMA2_ERROR}")
  endif()
endif()
