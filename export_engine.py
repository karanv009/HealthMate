
"""JSON and CSV export engine for MediSync AI."""

import json
import csv
from io import StringIO

from schemas import ExtractionResult


EXPORT_COLUMNS = [
    "category",
    "action",
    "details",
    "timing",
    "evidence"
]


def validate_actions(actions):
    """Validate reviewed actions before exporting."""

    result = ExtractionResult.model_validate(
        {"actions": actions}
    )

    return result.model_dump()["actions"]


def export_json(actions):
    """Convert reviewed health actions into JSON."""

    validated_actions = validate_actions(actions)

    data = {
        "actions": validated_actions
    }

    return json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    )


def safe_cell(value):
    """Prevent spreadsheet formula injection."""

    if isinstance(value, str):

        if (
            value.lstrip().startswith(
                ("=", "+", "-", "@")
            )
            or value.startswith(("\t", "\r", "\n"))
        ):
            return "'" + value

    return value


def export_csv(actions):
    """Convert reviewed health actions into CSV."""

    validated_actions = validate_actions(actions)

    output = StringIO(newline="")

    writer = csv.DictWriter(
        output,
        fieldnames=EXPORT_COLUMNS
    )

    writer.writeheader()

    for action in validated_actions:

        safe_action = {
            key: safe_cell(value)
            for key, value in action.items()
        }

        writer.writerow(safe_action)

    return output.getvalue()
