from demo import is_demo_mode_enabled, load_demo_scenarios, run_demo_turn


def _scenario_text(scenario_id: str) -> str:
    scenario = next(item for item in load_demo_scenarios() if item["scenario_id"] == scenario_id)
    return "\n".join(scenario["claimant_turns"])


def test_demo_scenarios_load() -> None:
    scenarios = load_demo_scenarios()

    assert len(scenarios) == 6
    assert {scenario["scenario_id"] for scenario in scenarios} == {
        "home_water_damage",
        "auto_collision",
        "theft_property_loss",
        "travel_claim",
        "medical_reimbursement",
        "unclear_claim",
    }


def test_missing_gemini_key_selects_deterministic_demo_mode() -> None:
    assert is_demo_mode_enabled({}) is True
    assert is_demo_mode_enabled({"GOOGLE_API_KEY": "demo-key"}) is False


def test_home_water_damage_extracts_loss_type_and_missing_items() -> None:
    workflow = run_demo_turn(None, _scenario_text("home_water_damage"))

    assert workflow["claim_classification"]["claim_type"] == "home_water_damage"
    assert "photos" in workflow["normalized_claim"]["evidence_available"]
    required_docs = workflow["coverage_evidence_decision"]["required_documents"]
    assert "Mitigation or drying invoice" in required_docs
    assert "Repair estimate or contractor assessment" in required_docs


def test_auto_collision_flags_injury_safety() -> None:
    workflow = run_demo_turn(None, _scenario_text("auto_collision"))

    assert workflow["claim_classification"]["claim_type"] == "auto_collision"
    assert workflow["fraud_safety_gate"]["final_routing_decision"] == "emergency_escalation"
    signal_ids = {signal["signal_id"] for signal in workflow["fraud_safety_gate"]["signals"]}
    assert "SAFETY-001" in signal_ids


def test_theft_scenario_requests_report_or_evidence_details() -> None:
    workflow = run_demo_turn(None, _scenario_text("theft_property_loss"))

    assert workflow["claim_classification"]["claim_type"] == "theft_property_loss"
    packet = workflow["claim_intake_packet"]
    checklist_items = {item["item"] for item in packet["required_documents"]}
    assert "Police report number or theft report" in checklist_items
    signal_ids = {signal["signal_id"] for signal in workflow["fraud_safety_gate"]["signals"]}
    assert "THEFT-002" in signal_ids


def test_deterministic_mode_does_not_claim_coverage_payment_or_approval() -> None:
    workflow = run_demo_turn(None, _scenario_text("travel_claim"))
    text = " ".join(
        [
            workflow["claim_intake_packet"]["claimant_next_message"],
            workflow["claim_intake_packet"]["adjuster_handoff_summary"],
        ]
    ).lower()

    blocked_phrases = [
        "coverage is approved",
        "claim is approved",
        "will be paid",
        "payment is guaranteed",
        "covered loss",
        "liability is accepted",
    ]
    assert not any(phrase in text for phrase in blocked_phrases)
