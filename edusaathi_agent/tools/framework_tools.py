
"""Tools for retrieving EduSaathi's official assessment framework."""

from edusaathi_agent.framework.parameters import (
    FRAMEWORK_ID,
    FRAMEWORK_VERSION,
    PARAMETERS,
    get_all_parameters,
    get_parameters_by_category,
)


def get_framework_parameters(category_code: str = "") -> dict:
    """
    Retrieve EduSaathi's official 45-parameter framework.

    Args:
        category_code: Optional category code A-H.
                       Leave empty to retrieve all 45 parameters.

    Returns:
        Framework metadata and the requested parameter definitions.
    """

    if category_code:
        category_code = category_code.strip().upper()

        if category_code not in "ABCDEFGH" or len(category_code) != 1:
            return {
                "status": "error",
                "message": "Invalid category. Use A, B, C, D, E, F, G or H."
            }

        parameters = get_parameters_by_category(category_code)

    else:
        parameters = get_all_parameters()

    return {
        "status": "success",
        "framework_id": FRAMEWORK_ID,
        "framework_version": FRAMEWORK_VERSION,
        "total_parameters": len(PARAMETERS),
        "returned_parameters": len(parameters),
        "parameters": list(parameters.values()),
    }
