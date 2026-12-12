from agents.assessment_agent import evaluate_answers


def test_evaluate_answers_calculates_score():
    questions = [
        {"question": "A?", "answer": "Yes", "explanation": "Supported"},
        {"question": "B?", "answer": "No", "explanation": "Supported"},
    ]
    result = evaluate_answers(questions, {0: "yes", 1: "maybe"}, "Photosynthesis")
    assert result["score"] == 50.0
    assert result["correct"] == 1
    assert result["total"] == 2
    assert result["weak_topics"] == ["Photosynthesis"]
