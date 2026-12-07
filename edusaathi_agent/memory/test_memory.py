from .database import get_connection
from .memory_service import save_observation, get_student_observations

STUDENT_ID = "student_001"

# Create a test student
connection = get_connection()
connection.execute("""
    INSERT OR IGNORE INTO students (student_id, name, current_class)
    VALUES (?, ?, ?)
""", (STUDENT_ID, "Aarav", "Class 11"))
connection.commit()
connection.close()

# Record one observation against parameter P07
observation_id = save_observation(
    student_id=STUDENT_ID,
    parameter_id="P07",
    activity_name="Logic Puzzle",
    evidence_type="game_performance",
    response_data={"puzzle": "Number pattern"},
    outcome_data={"correct": True},
    difficulty_level="medium"
)

# Retrieve the student's evidence
observations = get_student_observations(STUDENT_ID)

print("\nStudent observations:")
for observation in observations:
    print(observation)

print("\nTest completed successfully!")