"""
EDUSAATHI DATABASE
------------------

PURPOSE
This file creates and maintains EduSaathi's local SQLite database.

WHY SQLITE?
SQLite stores structured information in a local database file.
It is useful during development because it does not require a
separate database server.

DATABASE TABLES
1. students:
   Stores each student's basic profile and self-reported information.

2. parameters:
   Stores the fixed 45 parameters from the EDUS-PF framework.

3. observations:
   Stores evidence collected about a student. Each observation
   retains its activity, rubric, framework version and source.

4. conversation_summaries:
   Stores selected summaries from conversations, rather than
   automatically saving every raw chat message.

MIGRATIONS
A migration upgrades an existing database without deleting its data.
This file checks which columns already exist before adding new ones.

IMPORTANT
Never delete the existing database just to update its structure.
Historical student evidence must remain intact.
"""

import sqlite3
from pathlib import Path


# ---------------------------------------------------------
# DATABASE LOCATION
# ---------------------------------------------------------

CURRENT_DIR = Path(__file__).resolve().parent
DATABASE_PATH = CURRENT_DIR / "edusaathi.db"

FRAMEWORK_ID = "EDUS-PF"
FRAMEWORK_VERSION = "1.0.0"


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

def get_connection():
    """
    Opens a connection to the EduSaathi database.

    Foreign-key enforcement makes SQLite check relationships
    between students, observations and conversation summaries.
    """

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ---------------------------------------------------------
# TABLE CREATION
# ---------------------------------------------------------

def create_tables():
    """
    Creates all required tables if they do not already exist.

    CREATE TABLE IF NOT EXISTS preserves existing tables.
    It does not delete or replace their contents.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                date_of_birth TEXT,
                current_class TEXT,
                academic_board TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parameters (
                parameter_id TEXT PRIMARY KEY,
                category_code TEXT NOT NULL,
                category_name TEXT NOT NULL,
                parameter_name TEXT NOT NULL,
                framework_id TEXT NOT NULL,
                framework_version TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                observation_id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL,
                parameter_id TEXT NOT NULL,
                activity_name TEXT NOT NULL,
                activity_version TEXT,
                rubric_version TEXT,
                framework_id TEXT NOT NULL,
                framework_version TEXT NOT NULL,
                evidence_type TEXT NOT NULL,
                response_data TEXT,
                outcome_data TEXT,
                difficulty_level TEXT,
                observed_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id)
                    REFERENCES students(student_id),
                FOREIGN KEY (parameter_id)
                    REFERENCES parameters(parameter_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_summaries (
                summary_id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL,
                session_id TEXT,
                summary_text TEXT NOT NULL,
                key_points TEXT,
                source_type TEXT NOT NULL,
                consent_confirmed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id)
                    REFERENCES students(student_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ---------------------------------------------------------
# SAFE DATABASE MIGRATIONS
# ---------------------------------------------------------

def add_missing_columns(table_name, columns):
    """
    Adds columns to an existing table without removing old data.

    PRAGMA table_info tells us which columns already exist.

    For example:
    If students already has 'name' but does not have 'school_name',
    only 'school_name' will be added.

    table_name and column definitions below are internal constants,
    not values supplied by students.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(f"PRAGMA table_info({table_name})")
        existing_columns = {
            row["name"] for row in cursor.fetchall()
        }

        for column_name, column_definition in columns.items():

            if column_name not in existing_columns:
                cursor.execute(
                    f"ALTER TABLE {table_name} "
                    f"ADD COLUMN {column_name} {column_definition}"
                )

                print(
                    f"Added column: {table_name}.{column_name}"
                )

        connection.commit()

    finally:
        connection.close()


def run_migrations():
    """
    Upgrades the database to the current application structure.

    This function is safe to run repeatedly.
    It never drops tables or deletes existing observations.
    """

    student_columns = {
        "school_name": "TEXT",
        "subjects": "TEXT",
        "self_reported_interests": "TEXT",
        "self_reported_preferences": "TEXT",
        "preferred_language": "TEXT",
        "updated_at": "TEXT",
    }

    observation_columns = {
        "source_description": "TEXT",
    }

    add_missing_columns("students", student_columns)
    add_missing_columns("observations", observation_columns)

    print("Database migrations completed successfully!")


# ---------------------------------------------------------
# FRAMEWORK PARAMETER REGISTRATION
# ---------------------------------------------------------

def seed_parameters():
    """
    Registers the 45 permanent EDUS-PF framework parameters.

    INSERT OR IGNORE prevents duplicate parameter records.
    Existing parameter records are not overwritten.

    Parameter IDs are permanent identifiers. Their meanings
    are defined by the framework version.
    """

    parameters = [

        # A: Vocational Interests
        ("P01", "A", "Vocational Interests", "Realistic Orientation"),
        ("P02", "A", "Vocational Interests", "Investigative Orientation"),
        ("P03", "A", "Vocational Interests", "Artistic Orientation"),
        ("P04", "A", "Vocational Interests", "Social Orientation"),
        ("P05", "A", "Vocational Interests", "Enterprising Orientation"),
        ("P06", "A", "Vocational Interests", "Conventional Orientation"),

        # B: Cognitive Abilities
        ("P07", "B", "Cognitive Abilities", "Fluid Reasoning"),
        ("P08", "B", "Cognitive Abilities", "Verbal Comprehension"),
        ("P09", "B", "Cognitive Abilities", "Quantitative Reasoning"),
        ("P10", "B", "Cognitive Abilities", "Visual-Spatial Reasoning"),
        ("P11", "B", "Cognitive Abilities", "Working Memory"),
        ("P12", "B", "Cognitive Abilities", "Auditory Processing"),
        ("P13", "B", "Cognitive Abilities", "Processing Speed"),

        # C: Executive Functions and Learning
        ("P14", "C", "Executive Functions and Learning", "Sustained and Selective Attention"),
        ("P15", "C", "Executive Functions and Learning", "Inhibitory Control"),
        ("P16", "C", "Executive Functions and Learning", "Cognitive Flexibility"),
        ("P17", "C", "Executive Functions and Learning", "Planning and Prioritisation"),
        ("P18", "C", "Executive Functions and Learning", "Metacognitive Awareness"),
        ("P19", "C", "Executive Functions and Learning", "Self-Regulated Learning"),

        # D: Personality and Temperament
        ("P20", "D", "Personality and Temperament", "Openness to Experience"),
        ("P21", "D", "Personality and Temperament", "Conscientiousness"),
        ("P22", "D", "Personality and Temperament", "Extraversion"),
        ("P23", "D", "Personality and Temperament", "Agreeableness"),
        ("P24", "D", "Personality and Temperament", "Emotional Reactivity"),

        # E: Social and Emotional
        ("P25", "E", "Social and Emotional", "Emotional Awareness"),
        ("P26", "E", "Social and Emotional", "Emotional Regulation"),
        ("P27", "E", "Social and Emotional", "Empathy and Perspective-Taking"),
        ("P28", "E", "Social and Emotional", "Communication and Active Listening"),
        ("P29", "E", "Social and Emotional", "Collaboration and Conflict Resolution"),
        ("P30", "E", "Social and Emotional", "Ethical and Responsible Judgement"),

        # F: Motivation and Work Values
        ("P31", "F", "Motivation and Work Values", "Achievement Orientation"),
        ("P32", "F", "Motivation and Work Values", "Independence and Autonomy"),
        ("P33", "F", "Motivation and Work Values", "Recognition and Advancement"),
        ("P34", "F", "Motivation and Work Values", "Relationships and Belonging"),
        ("P35", "F", "Motivation and Work Values", "Support Preferences"),
        ("P36", "F", "Motivation and Work Values", "Working-Condition Preferences"),

        # G: Career Adaptability and Decision-Making
        ("P37", "G", "Career Adaptability and Decision-Making", "Future Orientation"),
        ("P38", "G", "Career Adaptability and Decision-Making", "Personal Agency"),
        ("P39", "G", "Career Adaptability and Decision-Making", "Exploratory Curiosity"),
        ("P40", "G", "Career Adaptability and Decision-Making", "Career Self-Efficacy"),
        ("P41", "G", "Career Adaptability and Decision-Making", "Career Decision-Making Competence"),

        # H: Spirituality, Meaning and Inner Development
        ("P42", "H", "Spirituality, Meaning and Inner Development", "Sense of Purpose and Meaning"),
        ("P43", "H", "Spirituality, Meaning and Inner Development", "Spiritual Connectedness"),
        ("P44", "H", "Spirituality, Meaning and Inner Development", "Inner Peace and Reflective Awareness"),
        ("P45", "H", "Spirituality, Meaning and Inner Development", "Awe, Wonder and Transcendence"),
    ]

    connection = get_connection()

    try:
        cursor = connection.cursor()

        for parameter in parameters:
            cursor.execute("""
                INSERT OR IGNORE INTO parameters (
                    parameter_id,
                    category_code,
                    category_name,
                    parameter_name,
                    framework_id,
                    framework_version
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                *parameter,
                FRAMEWORK_ID,
                FRAMEWORK_VERSION,
            ))

        connection.commit()

        cursor.execute("SELECT COUNT(*) FROM parameters")
        count = cursor.fetchone()[0]

        print(f"Parameters registered: {count}")

    finally:
        connection.close()


# ---------------------------------------------------------
# DATABASE INITIALISATION
# ---------------------------------------------------------

def initialise_database():
    """
    Runs the complete database setup process.

    Order matters:
    1. Create missing tables.
    2. Upgrade existing tables.
    3. Register the 45 framework parameters.
    """

    create_tables()
    run_migrations()
    seed_parameters()

    print(f"Database location: {DATABASE_PATH}")


if __name__ == "__main__":
    initialise_database()