
from pydantic import ValidationError
from schemas import ExtractionResult

print("Starting schema testing...")

valid_data = {
    "actions": [
        {
            "category": "Appointment",
            "action": "Follow-up appointment",
            "details": "",
            "timing": "Monday",
            "evidence": "Follow-up appointment on Monday."
        }
    ]
}

# Test 1: Valid data
try:
    result = ExtractionResult.model_validate(valid_data)
    print("\nTest 1: PASSED")
    print(result.model_dump_json(indent=4))

except ValidationError as error:
    print("\nTest 1: FAILED")
    print(error)


# Test 2: Invalid category
invalid_data = {
    "actions": [
        {
            "category": "InvalidCategory",
            "action": "Follow-up appointment",
            "details": "",
            "timing": "Monday",
            "evidence": "Follow-up appointment on Monday."
        }
    ]
}

try:
    ExtractionResult.model_validate(invalid_data)
    print("\nTest 2: FAILED")

except ValidationError:
    print("\nTest 2: PASSED")
    print("Invalid category successfully rejected.")


# Test 3: Empty actions
try:
    ExtractionResult.model_validate({"actions": []})
    print("\nTest 3: PASSED")

except ValidationError:
    print("\nTest 3: FAILED")


print("\nSchema testing completed.")
