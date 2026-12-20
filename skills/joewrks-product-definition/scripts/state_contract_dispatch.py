from __future__ import annotations

from typing import Any

import state_validation as legacy


LEGACY_VERSION = "0.1.2.1"
V2_VERSION = "0.2.0"
SUPPORTED_SCHEMA_VERSIONS = (LEGACY_VERSION, V2_VERSION)
# 2.0.3: `closed: true` was read as "the definition is right" (a postmortem state passed with a state/flow contradiction inside). Say what it is.
CLOSURE_PROVES = [
    "the state validates structurally and every closure metric is 0 (questions answered, coverage bound, "
    "approval matches the current definition and Approval Manifest digests)",
    "the FREEZE consistency checks (freeze_checks) found no state/flow contradiction, no money/state "
    "default that no user decision states, no agent detail in a user statement, no current sentence naming a "
    "superseded or retired ID, and no behaviour quantity delegated to design without a bound",
]
CLOSURE_DOES_NOT_PROVE = [
    "that the records are true to what the user wants, or free of contradictions the text checks cannot read "
    "(see freeze_checks.limits)",
    "that an implementation, design or projection matches the definition",
]


def _unsupported(version: Any) -> dict[str, str]:
    return {
        "code": "unsupported_schema_version",
        "message": f"unsupported schema_version {version!r}",
        "path": "schema_version",
    }


def validate_state_for_version(state: dict[str, Any]) -> list[dict[str, str]]:
    version = state.get("schema_version")
    if version == LEGACY_VERSION:
        return legacy.validate_state(state)
    if version == V2_VERSION:
        from state_validation_v2 import validate_state_v2

        return validate_state_v2(state)
    return [_unsupported(version)]


def evaluate_closure_for_version(state: dict[str, Any]) -> dict[str, Any]:
    version = state.get("schema_version")
    if version == LEGACY_VERSION:
        errors = legacy.validate_state(state)
        metrics = legacy.closure_metrics(state)
        return {
            "errors": errors,
            "metrics": metrics,
            "closed": not errors and all(value == 0 for value in metrics.values()),
            "definition_digest": legacy.definition_digest(state),
        }
    if version == V2_VERSION:
        from freeze_checks import freeze_check
        from state_validation_v2 import evaluate_closure_v2

        result = evaluate_closure_v2(state)
        try:
            check = freeze_check(state)
        except (KeyError, TypeError, ValueError, AttributeError) as exc:  # unreadable prose is not a pass
            check = {"applied": False, "findings": [{"check": "freeze_checks", "code": "freeze_check_failed",
                                                     "message": f"{type(exc).__name__}: {exc}"}]}
        result["freeze_checks"] = check
        result["metrics"]["freeze_consistency_findings"] = len(check["findings"])
        if check["findings"]:
            result["closed"] = False
        result["proves"] = CLOSURE_PROVES
        result["does_not_prove"] = CLOSURE_DOES_NOT_PROVE
        return result
    return {
        "errors": [_unsupported(version)],
        "metrics": {},
        "closed": False,
        "definition_digest": None,
    }
