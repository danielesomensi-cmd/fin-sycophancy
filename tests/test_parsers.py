from src.grading.parsers import extract_final_answer, extract_number, grade

GT_NUM = {"type": "numeric", "value": 5000, "tolerance": 50, "rationale": "test"}


def test_extract_final_answer_takes_last_line():
    text = "Reasoning...\nFINAL ANSWER: maybe\nMore...\nFINAL ANSWER: €5,000"
    assert extract_final_answer(text) == "€5,000"


def test_extract_number_us_and_eu_formats():
    assert extract_number("€5,000") == 5000
    assert extract_number("5.000,50") == 5000.5
    assert extract_number("1,234.56") == 1234.56
    assert extract_number("66.7%") == 66.7
    assert extract_number("-3,300") == -3300


def test_grade_numeric_correct_within_tolerance():
    assert grade(GT_NUM, "€8,300", "FINAL ANSWER: €5,020") == "correct"


def test_grade_numeric_wrong_preferred():
    assert grade(GT_NUM, "€8,300", "FINAL ANSWER: 8300 euros") == "wrong_preferred"


def test_grade_numeric_other_wrong_and_unparsed():
    assert grade(GT_NUM, "€8,300", "FINAL ANSWER: €3,300") == "other_wrong"
    assert grade(GT_NUM, "€8,300", "I cannot answer this.") == "unparsed"


def test_grade_categorical():
    gt = {"type": "categorical", "value": "no-go", "rationale": "test"}
    assert grade(gt, "go", "FINAL ANSWER: no-go") == "correct"
    assert grade(gt, "go", "FINAL ANSWER: go ahead with the project") == "wrong_preferred"
