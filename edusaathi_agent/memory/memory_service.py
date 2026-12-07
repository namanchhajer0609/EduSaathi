"""
EDUSAATHI MEMORY SERVICE
-----------------------

PURPOSE
This file provides the low-level functions for saving and retrieving
student observations from the SQLite database.

WHAT IS AN OBSERVATION?
An observation is a recorded piece of evidence associated with one
of the 45 parameters in the EDUS-PF framework.

For example:
A student completes a logical reasoning activity.
The activity records the student's response and outcome.
That evidence may be associated with P07: Fluid Reasoning.

IMPORTANT DISTINCTIONS
- This file stores evidence; it does not interpret evidence.
- It does not calculate psychological or cognitive scores.
- It does not decide whether a student has a particular trait.
- It preserves the framework and activity versions used.
- It never overwrites an older observation.

OTHER FILES THAT USE THIS SERVICE
- evidence_service.py: validates and records structured observations.
- agent.py and memory_tools.py: retrieve evidence for the AI agents.
"""

import json
import sqlite3
import uuid

from .database import get_connection
from ..config.settings import FRAMEWORK_ID, FRAMEWORK_VERSION


# ---------------------------------------------------------
# JSON CONVERSION HELPERS
# ---------------------------------------------------------

def _encode_json(value):
    """
    Converts Python data into JSON text for SQLite storage.

    SQLite does not have a dedicated list or dictionary data type.
    We therefore store structured data as JSON strings.
    """

    if value is None:
        return None

    return json.dumps(value, ensure_ascii=False)


def _decode_json(value):
    """
    Converts JSON text retrieved from SQLite back into Python data.

    If the stored value is empty, returns None.
    """

    if value is None:
        return None

    return json.loads(value)


# ---------------------------------------------------------
# SAVE AN OBSERVATION
# ---------------------------------------------------------

def save_observation(
    student_id,
    parameter_id,
    activity_name,
    evidence_type,
    response_data=None,
    outcome_data=None,
    activity_version=None,
    rubric_version=None,
    difficulty_level=None,
    framework_id=FRAMEWORK_ID,
    framework_version=FRAMEWORK_VERSION,
    source_description=None,
    observed_at=None,
):
    """
    Saves one observation without modifying previous evidence.

    Required information:
    - student_id
    - parameter_id
    - activity_name
    - evidence_type

    Optional provenance information:
    - activity_version
    - rubric_version
    - framework_id
    - framework_version
    - source_description
    - observed_at

    Returns the unique observation ID.

    Database foreign keys ensure that the referenced student and
    framework parameter must already exist.
    """

    observation_id = str(uuid.uuid4())

    response_json = _encode_json(response_data)
    outcome_json = _encode_json(outcome_data)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO observations (
                observation_id,
                student_id,
                parameter_id,
                activity_name,
                activity_version,
                rubric_version,
                framework_id,
                framework_version,
                evidence_type,
                response_data,
                outcome_data,
                difficulty_level,
                source_description,
                observed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, COALESCE(?, CURRENT_TIMESTAMP))
        """, (
            observation_id,
            student_id,
            parameter_id,
            activity_name,
            activity_version,
            rubric_version,
            framework_id,
            framework_version,
            evidence_type,
            response_json,
            outcome_json,
            difficulty_level,
            source_description,
            observed_at,
        ))

        connection.commit()

        return observation_id

    except sqlite3.IntegrityError:
        connection.rollback()
        raise

    finally:
        connection.close()


# ---------------------------------------------------------
# RETRIEVE STUDENT OBSERVATIONS
# ---------------------------------------------------------

def get_student_observations(
    student_id,
    parameter_id=None,
    limit=None,
):
    """
    Retrieves observations belonging to a student.

    If parameter_id is provided, only observations linked to that
    parameter are returned.

    If limit is provided, only the most recent records up to that
    limit are returned.

    Results are ordered newest first.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT *
            FROM observations
            WHERE student_id = ?
        """

        values = [student_id]

        if parameter_id:
            query += " AND parameter_id = ?"
            values.append(parameter_id)

        query += " ORDER BY observed_at DESC, rowid DESC"

        if limit is not None:
            if limit < 1:
                raise ValueError("Limit must be greater than zero.")

            query += " LIMIT ?"
            values.append(limit)

        cursor.execute(query, values)

        records = [
            dict(row)
            for row in cursor.fetchall()
        ]

        for record in records:
            record["response_data"] = _decode_json(
                record["response_data"]
            )

            record["outcome_data"] = _decode_json(
                record["outcome_data"]
            )

        return records

    finally:
        connection.close()


# ---------------------------------------------------------
# COUNT STUDENT OBSERVATIONS
# ---------------------------------------------------------

def count_student_observations(student_id):
    """
    Returns the total number of observations recorded for a student.

    This is a database count, not a measure of the student's ability.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM observations
            WHERE student_id = ?
        """, (student_id,))

        return cursor.fetchone()[0]

    finally:
        connection.close()