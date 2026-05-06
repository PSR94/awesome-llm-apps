"""Local deterministic demo mode for synthetic FNOL intake scenarios."""

from __future__ import annotations

import re
from typing import Any

try:
    from .policies import (
        apply_coverage_and_evidence_rules,
        build_claim_intake_packet,
        fraud_signal_and_safety_gate,
        generate_document_checklist,
        validate_required_claim_fields,
    )
except ImportError:
    from policies import (
        apply_coverage_and_evidence_rules,
        build_claim_intake_packet,
        fraud_signal_and_safety_gate,
        generate_document_checklist,
        validate_required_claim_fields,
    )


DEMO_MODE_LABEL = "Mode: Local deterministic demo"


DEMO_SCENARIOS: list[dict[str, Any]] = [
    {
        "scenario_id": "home_water_damage",
        "title": "Home water damage",
        "claim_type": "home_water_damage",
        "claimant_turns": [
            "My name is Synthetic Home Claimant. Email demo.home@example.invalid. Policy DEMO-HOME-001. On May 2, 2026 a supply line leaked in the utility room at a synthetic townhouse in Demo City. Water damaged flooring and drywall. I have photos but no mitigation invoice or contractor estimate yet."
        ],
        "expected_extracted_facts": {
            "policyholder_name": "Synthetic Home Claimant",
            "policy_number": "DEMO-HOME-001",
            "loss_type": "home_water_damage",
            "evidence_available": ["photos"],
        },
        "expected_missing_items": [
            "Mitigation or drying invoice",
            "Repair estimate or contractor assessment",
        ],
        "expected_routing_result": "needs_docs",
        "expected_safety_escalation_flags": [],
    },
    {
        "scenario_id": "auto_collision",
        "title": "Auto collision",
        "claim_type": "auto_collision",
        "claimant_turns": [
            "This is Synthetic Auto Claimant, policy DEMO-AUTO-002, contact by email demo.auto@example.invalid. On May 3, 2026 another vehicle hit my parked car near a synthetic intersection in Demo City. A passenger reported neck pain and went to urgent care. Police report DEMO-REPORT-2002 is available and I have photos, tow receipt, and other driver information."
        ],
        "expected_extracted_facts": {
            "policyholder_name": "Synthetic Auto Claimant",
            "policy_number": "DEMO-AUTO-002",
            "loss_type": "auto_collision",
            "injuries_or_safety_concerns": ["neck pain", "urgent care"],
        },
        "expected_missing_items": ["Repair estimate or tow/storage invoice"],
        "expected_routing_result": "emergency_escalation",
        "expected_safety_escalation_flags": ["SAFETY-001"],
    },
    {
        "scenario_id": "theft_property_loss",
        "title": "Theft / property loss",
        "claim_type": "theft_property_loss",
        "claimant_turns": [
            "I am Synthetic Theft Claimant, policy DEMO-RENT-003, demo.theft@example.invalid. On May 4, 2026 a tablet and headphones were stolen from my bag at a synthetic coworking lobby in Demo City. I have receipts and serial numbers but have not filed a police report yet."
        ],
        "expected_extracted_facts": {
            "policyholder_name": "Synthetic Theft Claimant",
            "policy_number": "DEMO-RENT-003",
            "loss_type": "theft_property_loss",
            "evidence_available": ["receipts", "serial numbers"],
        },
        "expected_missing_items": ["Police report number or theft report"],
        "expected_routing_result": "needs_docs",
        "expected_safety_escalation_flags": ["THEFT-002"],
    },
    {
        "scenario_id": "travel_claim",
        "title": "Travel claim",
        "claim_type": "travel_delay_cancellation",
        "claimant_turns": [
            "My name is Synthetic Travel Claimant. Policy DEMO-TRAVEL-004 and email demo.travel@example.invalid. On May 5, 2026 a synthetic airline cancelled the Demo City to Sample Island trip due to weather. I have the carrier cancellation notice, itinerary, hotel receipts, tour confirmation, and refund email."
        ],
        "expected_extracted_facts": {
            "policyholder_name": "Synthetic Travel Claimant",
            "policy_number": "DEMO-TRAVEL-004",
            "loss_type": "travel_delay_cancellation",
            "evidence_available": ["carrier cancellation notice", "itinerary", "receipts"],
        },
        "expected_missing_items": [],
        "expected_routing_result": "ready_for_adjuster",
        "expected_safety_escalation_flags": [],
    },
    {
        "scenario_id": "medical_reimbursement",
        "title": "Medical reimbursement",
        "claim_type": "health_medical_reimbursement",
        "claimant_turns": [
            "This is Synthetic Medical Claimant, member policy DEMO-MED-005, email demo.medical@example.invalid. On May 1, 2026 I paid an out-of-network clinic in Demo City for clinic services and need reimbursement review. I have an itemized provider bill and proof of payment but no explanation of benefits yet."
        ],
        "expected_extracted_facts": {
            "policyholder_name": "Synthetic Medical Claimant",
            "policy_number": "DEMO-MED-005",
            "loss_type": "health_medical_reimbursement",
            "evidence_available": ["itemized provider bill", "proof of payment"],
        },
        "expected_missing_items": ["Explanation of benefits or denial notice"],
        "expected_routing_result": "needs_docs",
        "expected_safety_escalation_flags": [],
    },
    {
        "scenario_id": "unclear_claim",
        "title": "Unclear claim",
        "claim_type": "other",
        "claimant_turns": [
            "Something happened at a synthetic location last week. I am not sure what policy applies or the exact date. I lost some items and maybe there was property damage. Please start an intake."
        ],
        "expected_extracted_facts": {
            "loss_type": "other",
            "incident_description": "Unclear loss with missing core facts.",
        },
        "expected_missing_items": [
            "policyholder_name",
            "contact_method",
            "date_of_loss",
        ],
        "expected_routing_result": "needs_docs",
        "expected_safety_escalation_flags": ["FACTS-001"],
    },
]


def is_demo_mode_enabled(settings: Any = None) -> bool:
    """Return True when credentials are absent or demo mode is explicitly requested."""

    if settings is None:
        return True
    placeholders = {"", "replace-me", "your-google-api-key", "your-gemini-api-key"}
    if isinstance(settings, dict):
        explicit = str(settings.get("FNOL_DEMO_MODE", "")).strip().lower()
        has_key = any(
            str(settings.get(key, "")).strip().lower() not in placeholders
            for key in ("GOOGLE_API_KEY", "GEMINI_API_KEY")
        )
    else:
        explicit = str(getattr(settings, "FNOL_DEMO_MODE", "")).strip().lower()
        has_key = any(
            str(getattr(settings, key, "")).strip().lower() not in placeholders
            for key in ("GOOGLE_API_KEY", "GEMINI_API_KEY")
        )
    return explicit in {"1", "true", "yes", "on"} or not has_key


def load_demo_scenarios() -> list[dict[str, Any]]:
    return [dict(scenario) for scenario in DEMO_SCENARIOS]


def run_demo_turn(session_state: dict[str, Any] | None, claimant_text: str) -> dict[str, Any]:
    """Run deterministic extraction and policy rules for the accumulated transcript."""

    transcript = str(claimant_text or "").strip()
    if not transcript:
        return _with_demo_marker(build_initial_workflow_state())

    claim = _extract_claim(transcript)
    classification = _classify_claim(claim, transcript)
    validation = validate_required_claim_fields(claim)
    coverage = apply_coverage_and_evidence_rules(claim, validation, classification)
    _apply_missing_document_overrides(coverage, transcript)
    checklist = generate_document_checklist(claim, classification, coverage)
    fraud_gate = fraud_signal_and_safety_gate(claim, validation, classification, coverage)
    packet = build_claim_intake_packet(
        claim,
        validation,
        classification,
        coverage,
        checklist,
        fraud_gate,
    )
    return _with_demo_marker(
        {
            "normalized_claim": claim,
            "field_validation": validation,
            "claim_classification": classification,
            "coverage_evidence_decision": coverage,
            "document_checklist": checklist,
            "fraud_safety_gate": fraud_gate,
            "claim_intake_packet": packet,
            "final_markdown": packet["markdown"],
        }
    )


def blank_claim() -> dict[str, Any]:
    return {
        "policyholder_name": "not specified",
        "policy_number": "not specified",
        "contact_method": "not specified",
        "date_of_loss": "not specified",
        "reported_date": "not specified",
        "loss_location": "not specified",
        "loss_description": "not specified",
        "estimated_loss_usd": None,
        "injuries_or_safety_concerns": [],
        "parties_involved": [],
        "evidence_available": [],
        "documents_mentioned": [],
        "missing_or_uncertain_facts": [],
        "raw_narrative_summary": "not specified",
        "assumptions": [],
    }


def build_initial_workflow_state() -> dict[str, Any]:
    claim = blank_claim()
    classification = {
        "claim_type": "other",
        "severity": "medium",
        "severity_rationale": "Waiting for claimant facts.",
        "likely_policy_line": "unknown",
        "loss_drivers": [],
        "claimant_needs": ["Provide initial loss facts."],
    }
    validation = validate_required_claim_fields(claim)
    coverage = apply_coverage_and_evidence_rules(claim, validation, classification)
    checklist = generate_document_checklist(claim, classification, coverage)
    fraud_gate = fraud_signal_and_safety_gate(claim, validation, classification, coverage)
    packet = build_claim_intake_packet(claim, validation, classification, coverage, checklist, fraud_gate)
    return {
        "normalized_claim": claim,
        "field_validation": validation,
        "claim_classification": classification,
        "coverage_evidence_decision": coverage,
        "document_checklist": checklist,
        "fraud_safety_gate": fraud_gate,
        "claim_intake_packet": packet,
        "final_markdown": packet["markdown"],
    }


def _with_demo_marker(workflow: dict[str, Any]) -> dict[str, Any]:
    workflow["mode"] = DEMO_MODE_LABEL
    workflow["model"] = DEMO_MODE_LABEL
    return workflow


def _apply_missing_document_overrides(coverage: dict[str, Any], text: str) -> None:
    lower = text.lower()
    overrides = [
        ("mitigation invoice", "Mitigation or drying invoice"),
        ("drying invoice", "Mitigation or drying invoice"),
        ("contractor estimate", "Repair estimate or contractor assessment"),
        ("repair estimate", "Repair estimate or contractor assessment"),
        ("police report", "Police report number or theft report"),
        ("explanation of benefits", "Explanation of benefits or denial notice"),
    ]
    for phrase, document in overrides:
        if (
            re.search(rf"\b(?:no|not filed|have not filed|do not have|don't have|without)\b[^.]*\b{re.escape(phrase)}\b", lower)
            or re.search(rf"\b{re.escape(phrase)}\b[^.]*\b(?:yet|not available|missing)\b", lower)
        ):
            if document not in coverage["required_documents"]:
                coverage["required_documents"].append(document)
            if not any(finding.get("document") == document for finding in coverage["findings"]):
                coverage["findings"].append(
                    {
                        "rule_id": "DEMO-DOC-001",
                        "severity": "medium",
                        "message": f"Claimant explicitly said this document is not available yet: {document}.",
                        "required_action": "collect_document",
                        "document": document,
                    }
                )
    if coverage["required_documents"] and coverage["routing_decision"] == "ready_for_adjuster":
        coverage["routing_decision"] = "needs_docs"
        coverage["audit_trail"].append("Demo rules kept routing at needs_docs because a missing document was explicitly stated.")


def _extract_claim(text: str) -> dict[str, Any]:
    lower = text.lower()
    claim = blank_claim()
    claim.update(
        {
            "policyholder_name": _first_match(
                text,
                [
                    r"\bmy name is\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3})",
                    r"\bthis is\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3})",
                    r"\bi am\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3})",
                    r"\bclaimant is\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3})",
                ],
            ),
            "policy_number": _first_match(text, [r"\b(?:policy|member policy)\s+([A-Z0-9][A-Z0-9-]{5,})\b"]),
            "contact_method": _first_match(text, [r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", r"\bcontact by ([^.]+)"]),
            "date_of_loss": _first_match(
                text,
                [
                    r"\b(?:on|since)\s+([A-Z][a-z]+ \d{1,2}, 20\d{2})\b",
                    r"\b(20\d{2}-\d{2}-\d{2})\b",
                ],
            ),
            "reported_date": "not specified",
            "loss_location": _extract_location(text),
            "loss_description": _description(text),
            "estimated_loss_usd": _estimated_loss(text),
            "injuries_or_safety_concerns": _safety_items(lower),
            "parties_involved": _parties(text),
            "evidence_available": _evidence_items(lower),
            "documents_mentioned": _document_items(text, lower),
            "missing_or_uncertain_facts": _uncertain_items(lower),
            "raw_narrative_summary": _description(text),
            "assumptions": ["Local deterministic demo extraction; no Gemini call was made."],
        }
    )
    return claim


def _classify_claim(claim: dict[str, Any], text: str) -> dict[str, Any]:
    lower = text.lower()
    if _has(lower, ["water", "leak", "flood", "sump", "drywall"]):
        claim_type = "home_water_damage"
        line = "homeowners"
    elif _has(lower, ["vehicle", "car", "collision", "hit", "driver", "tow"]):
        claim_type = "auto_collision"
        line = "auto"
    elif _has(lower, ["stolen", "theft", "stole", "taken from my bag"]):
        claim_type = "theft_property_loss"
        line = "renters or property"
    elif _has(lower, ["flight", "travel", "airline", "trip", "hotel", "itinerary"]):
        claim_type = "travel_delay_cancellation"
        line = "travel"
    elif _has(lower, ["medical", "clinic", "provider", "benefits", "reimbursement", "itemized"]):
        claim_type = "health_medical_reimbursement"
        line = "health"
    else:
        claim_type = "other"
        line = "unknown"

    safety = bool(claim["injuries_or_safety_concerns"])
    vague = claim_type == "other" or bool(claim["missing_or_uncertain_facts"])
    severity = "urgent" if safety else "high" if vague else "medium"
    return {
        "claim_type": claim_type,
        "severity": severity,
        "severity_rationale": (
            "Deterministic demo rules flagged injury or safety language."
            if safety
            else "Deterministic demo rules found missing or unclear core facts."
            if vague
            else "Deterministic demo rules identified routine intake follow-up needs."
        ),
        "likely_policy_line": line,
        "loss_drivers": _loss_drivers(claim_type),
        "claimant_needs": ["Missing information", "Recommended next question"],
    }


def _first_match(text: str, patterns: list[str]) -> str:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(1 if match.lastindex else 0).strip().rstrip(",.")
    return "not specified"


def _extract_location(text: str) -> str:
    return _first_match(
        text,
        [
            r"\bat\s+(a synthetic [^.]+?)(?:\.|,| on | and |$)",
            r"\bin\s+(Demo City|Sample Island|a synthetic [^.]+?)(?:\.|,| on | and |$)",
            r"\bnear\s+(a synthetic [^.]+?)(?:\.|,| on | and |$)",
        ],
    )


def _description(text: str) -> str:
    cleaned = " ".join(text.strip().split())
    return cleaned[:320] if cleaned else "not specified"


def _estimated_loss(text: str) -> float | None:
    match = re.search(r"\$\s?([\d,]+(?:\.\d{2})?)", text)
    return float(match.group(1).replace(",", "")) if match else None


def _safety_items(lower: str) -> list[str]:
    items: list[str] = []
    if _has(lower, ["neck pain", "injury", "injured", "hurt", "urgent care", "hospital"]):
        items.append("Injury or medical attention mentioned")
    if _has(lower, ["unsafe", "electrical", "sewage", "mold", "no place to live"]):
        items.append("Safety or habitability concern mentioned")
    return items


def _parties(text: str) -> list[str]:
    parties = []
    lower = text.lower()
    if "other driver" in lower or "another vehicle" in lower:
        parties.append("Other driver or vehicle mentioned")
    if "passenger" in lower:
        parties.append("Passenger mentioned")
    return parties


def _evidence_items(lower: str) -> list[str]:
    candidates = [
        ("photos", ["photo", "photos", "picture"]),
        ("video", ["video"]),
        ("tow receipt", ["tow receipt", "towed", "tow"]),
        ("police report", ["police report", "report"]),
        ("receipts", ["receipt", "receipts"]),
        ("serial numbers", ["serial"]),
        ("carrier cancellation notice", ["carrier cancellation", "cancellation notice", "airline"]),
        ("itinerary", ["itinerary"]),
        ("refund documentation", ["refund", "voucher", "credit"]),
        ("itemized provider bill", ["itemized", "provider bill"]),
        ("proof of payment", ["proof of payment", "paid"]),
        ("explanation of benefits", ["explanation of benefits", "eob"]),
        ("repair estimate", ["repair estimate", "contractor estimate"]),
        ("mitigation invoice", ["mitigation invoice", "drying invoice"]),
    ]
    return [label for label, needles in candidates if _has(lower, needles)]


def _document_items(text: str, lower: str) -> list[str]:
    docs = _evidence_items(lower)
    report = _first_match(text, [r"\b(?:police report|report)\s+([A-Z0-9-]{5,})\b"])
    if report != "not specified":
        docs.append(f"Report number {report}")
    return _dedupe(docs)


def _uncertain_items(lower: str) -> list[str]:
    missing = []
    if _has(lower, ["not sure what policy", "policy applies"]):
        missing.append("policy_number")
    if _has(lower, ["exact date", "last week"]):
        missing.append("date_of_loss")
    if _has(lower, ["maybe", "something happened"]):
        missing.append("loss_description")
    return missing


def _loss_drivers(claim_type: str) -> list[str]:
    return {
        "home_water_damage": ["source of water", "mitigation", "repair scope"],
        "auto_collision": ["impact facts", "injury", "vehicle damage"],
        "theft_property_loss": ["ownership proof", "report status", "loss location"],
        "travel_delay_cancellation": ["carrier disruption", "prepaid costs", "refunds"],
        "health_medical_reimbursement": ["service date", "itemized bill", "payment proof"],
    }.get(claim_type, ["unclear loss facts"])


def _has(text: str, needles: list[str]) -> bool:
    return any(needle in text for needle in needles)


def _dedupe(items: list[str]) -> list[str]:
    result = []
    seen = set()
    for item in items:
        key = item.lower()
        if key not in seen:
            result.append(item)
            seen.add(key)
    return result
