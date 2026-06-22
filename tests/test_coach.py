from voice_pitch_coach.coach import _extract_json, _fallback_result


def test_extract_json_from_markdown_block():
    payload = _extract_json('```json\n{"score": 7, "feedback": "Clear"}\n```')
    assert payload["score"] == 7


def test_fallback_result_scores_evidence():
    result = _fallback_result(
        "We saved one clinic 18 staff hours last month and want a second meeting.",
        "startup pitch",
        "seed investors",
        "earn a second meeting",
    )
    assert result.score >= 7
    assert result.next_question
