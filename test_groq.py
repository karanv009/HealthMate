
import json

from groq_engine import extract_actions


sample_report = """
SYNTHETIC MEDICAL REPORT - SOFTWARE TESTING ONLY

Medication:
Example Medication A is listed in the documented plan.
No dosage is specified.

Appointments:
A follow-up appointment has been requested for Monday.

Laboratory Tests:
A CBC laboratory test has been requested.

Lifestyle:
The clinician's lifestyle instruction is recorded
as Example Lifestyle Instruction A.
"""

print("Starting Groq extraction test...")

try:
    actions = extract_actions(sample_report)

    print("\nExtraction successful!")

    print(f"Total actions extracted: {len(actions)}")

    print(
        json.dumps(
            {"actions": actions},
            indent=4
        )
    )

except Exception as error:
    print("\nExtraction failed!")
    print(error)
