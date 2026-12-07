
from .parameters import (
    FRAMEWORK_ID,
    FRAMEWORK_VERSION,
    PARAMETERS,
)
from .categories import CATEGORIES


FRAMEWORK_VERSIONS = {
    "1.0.0": {
        "framework_id": "EDUS-PF",
        "version": "1.0.0",
        "status": "active",
        "description": "Initial EduSaathi 45-parameter framework.",
        "parameter_count": 45,
    }
}


def get_current_version():
    return FRAMEWORK_VERSIONS[FRAMEWORK_VERSION]


def get_version(version: str):
    return FRAMEWORK_VERSIONS.get(version)


def get_framework_metadata():
    return {
        "framework_id": FRAMEWORK_ID,
        "current_version": FRAMEWORK_VERSION,
        "parameter_count": len(PARAMETERS),
        "category_count": len(CATEGORIES),
        "versions": list(FRAMEWORK_VERSIONS.keys()),
    }


def validate_framework():
    expected_ids = {
        f"P{i:02d}" for i in range(1, 46)
    }

    actual_ids = set(PARAMETERS.keys())

    if actual_ids != expected_ids:
        raise ValueError(
            "Framework must contain exactly P01 through P45."
        )

    for category_code, category in CATEGORIES.items():
        for parameter_id in category["parameter_ids"]:
            if parameter_id not in PARAMETERS:
                raise ValueError(
                    f"{parameter_id} referenced by "
                    f"category {category_code} does not exist."
                )

            if PARAMETERS[parameter_id]["category"] != category_code:
                raise ValueError(
                    f"Category mismatch for {parameter_id}."
                )

    return True
