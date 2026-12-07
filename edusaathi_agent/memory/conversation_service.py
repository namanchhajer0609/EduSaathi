"""
EDUSAATHI CONVERSATION MEMORY
-----------------------------

PURPOSE
This file manages selected summaries from student conversations.

WHY DO WE NEED THIS?
A student may talk to EduSaathi across multiple sessions.
We want the system to retain useful context without requiring
the student to repeat everything.

WHAT IS STORED?
1. summary_id:
   A unique ID for this saved summary.

2. student_id:
   Identifies which student's memory this belongs to.

3. session_id:
   Connects the summary to the relevant ADK conversation session.

4. summary_text:
   A short natural-language summary of the conversation.

5. key_points:
   Important points stored as structured JSON.

6. source_type:
   Identifies whether the summary came from a student-confirmed
   conversation or another explicitly defined source.

7. consent_confirmed:
   Confirms that permission was obtained before saving.

IMPORTANT DESIGN DECISIONS
- This service does not automatically save raw chat transcripts.
- It does not convert a conversation into a psychological diagnosis.
- It does not create assessment scores.
- It does not overwrite older summaries.
- Multiple summaries can exist for the same student.

ADK SESSION MEMORY VS THIS DATABASE
ADK manages the active conversation and its session state.
This service stores selected long-term summaries in SQLite.
They serve different purposes.
"""

import json
import uuid

from .database import get_connection


# ---------------------------------------------------------
# SAVE A CONVERSATION SUMMARY
# ---------------------------------------------------------

def save_conversation_summary(
    student_id: str,
    summary_text: str,
    session_id: str = None,
    key_points: list = None,
    source_type: str = "student_confirmed",
    consent_confirmed: bool = False,
):
    """
    Saves a conversation summary for a student.

    Parameters
    ----------
    student_id:
        The ID of the student whose conversation is summarised.

    summary_text:
        A concise explanation of what was discussed.

    session_id:
        The ADK session ID associated with this conversation.

    key_points:
        A list of important points from the conversation.

    source_type:
        Describes where the summary came from.

    consent_confirmed:
        Must be True before the summary can be saved.

    Returns
    -------
    dict:
        The newly saved summary and its unique ID.

    Raises
    ------
    ValueError:
        If the summary is empty or consent was not confirmed.
    """

    if not consent_confirmed:
        raise ValueError(
            "Student confirmation is required before saving "
            "a conversation summary."
        )

    if not summary_text or not summary_text.strip():
        raise ValueError("Conversation summary cannot be empty.")

    allowed_source_types = {
        "student_confirmed",
        "agent_generated_confirmed",
    }

    if source_type not in allowed_source_types:
        raise ValueError("Invalid conversation summary source type.")

    if key_points is None:
        key_points = []

    if not isinstance(key_points, list):
        raise ValueError("key_points must be a list.")

    summary_id = str(uuid.uuid4())

    key_points_json = json.dumps(
        key_points,
        ensure_ascii=False,
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO conversation_summaries (
                summary_id,
                student_id,
                session_id,
                summary_text,
                key_points,
                source_type,
                consent_confirmed
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            summary_id,
            student_id,
            session_id,
            summary_text.strip(),
            key_points_json,
            source_type,
            1,
        ))

        connection.commit()

        return {
            "summary_id": summary_id,
            "student_id": student_id,
            "session_id": session_id,
            "summary_text": summary_text.strip(),
            "key_points": key_points,
            "source_type": source_type,
            "consent_confirmed": True,
        }

    finally:
        connection.close()


# ---------------------------------------------------------
# RETRIEVE ONE STUDENT'S CONVERSATION SUMMARIES
# ---------------------------------------------------------

def get_conversation_summaries(
    student_id: str,
    limit: int = 20,
):
    """
    Retrieves the most recent saved summaries for a student.

    The default limit is 20 to avoid loading an unlimited
    amount of conversation history into the agent's context.

    Returns summaries in newest-first order.
    """

    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM conversation_summaries
            WHERE student_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (student_id, limit))

        records = [
            dict(row)
            for row in cursor.fetchall()
        ]

        for record in records:
            record["key_points"] = (
                json.loads(record["key_points"])
                if record["key_points"]
                else []
            )

            record["consent_confirmed"] = bool(
                record["consent_confirmed"]
            )

        return records

    finally:
        connection.close()


# ---------------------------------------------------------
# RETRIEVE THE MOST RECENT SUMMARY
# ---------------------------------------------------------

def get_latest_conversation_summary(student_id: str):
    """
    Retrieves the latest saved conversation summary.

    Returns None if the student has no saved summaries.
    """

    summaries = get_conversation_summaries(
        student_id=student_id,
        limit=1,
    )

    return summaries[0] if summaries else None


# ---------------------------------------------------------
# DELETE A SPECIFIC SUMMARY
# ---------------------------------------------------------

def delete_conversation_summary(
    student_id: str,
    summary_id: str,
):
    """
    Deletes one summary belonging to the specified student.

    Both IDs are required so one student cannot accidentally
    delete another student's summary through this function.

    This does not delete assessment observations or other
    student records.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM conversation_summaries
            WHERE summary_id = ?
              AND student_id = ?
        """, (summary_id, student_id))

        deleted = cursor.rowcount > 0

        connection.commit()

        return {
            "deleted": deleted,
            "summary_id": summary_id,
        }

    finally:
        connection.close()