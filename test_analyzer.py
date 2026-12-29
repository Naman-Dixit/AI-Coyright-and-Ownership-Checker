from modules.analyzer import assess_submission

def base_data():
    return {
        "title": "Demo poster",
        "creator": "Student",
        "content_type": "Image",
        "jurisdiction": "India",
        "ai_involvement": "AI-assisted",
        "human_contribution": "Some editing",
        "third_party_material": "No",
        "permission_status": "Yes",
        "licence_status": "Checked",
        "commercial_use": "No",
        "source_recorded": True,
        "tool_terms_checked": True,
    }

def test_assessment_has_required_fields():
    result = assess_submission(base_data())
    assert "attention" in result
    assert "findings" in result
    assert "recommendations" in result
    assert "disclaimer" in result

def test_unknown_third_party_material_adds_review():
    data = base_data()
    data["third_party_material"] = "Not sure"
    result = assess_submission(data)
    assert any(x["area"] == "Third-party material" for x in result["findings"])

def test_commercial_use_is_flagged():
    data = base_data()
    data["commercial_use"] = "Yes"
    result = assess_submission(data)
    assert any(x["area"] == "Intended use" for x in result["findings"])
