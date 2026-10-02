"""Unit test PA8. Chạy: pytest pa8_qa/tests -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from googling import (  # noqa: E402
    US_STATES,
    Googling,
    Location,
    extract_bolded,
    extract_entities,
    load_landmarks,
)
from wiki import (  # noqa: E402
    NO_ANSWER,
    WikiQA,
    format_jeopardy,
    iter_pages,
    load_gold,
    load_wives,
)

DATA = Path(__file__).resolve().parents[1] / "data"


# --- hạ tầng: chạy được ngay ----------------------------------------------


def test_iter_pages_reads_title_and_text():
    pages = dict(iter_pages(DATA / "small-wiki.xml"))
    assert "Arnold Schwarzenegger" in pages
    assert "spouse" in pages["Arnold Schwarzenegger"]


def test_two_pages_lack_infobox():
    """Đề nói điểm tối đa Phần 1 là 18 chứ không phải 20, 'vì có hai bài
    không có Infobox trong tập train'. Data mẫu tái hiện điều đó."""
    no_infobox = [t for t, txt in iter_pages(DATA / "small-wiki.xml") if "{{Infobox" not in txt]
    assert len(no_infobox) >= 2, f"chỉ có {len(no_infobox)} trang thiếu Infobox"


def test_jeopardy_format():
    assert format_jeopardy("Arnold Schwarzenegger") == "Who is Arnold Schwarzenegger?"
    assert format_jeopardy(NO_ANSWER) == NO_ANSWER
    assert format_jeopardy("") == NO_ANSWER


def test_gold_supports_multiple_answers():
    gold = load_gold(DATA / "gold.txt")
    assert len(gold["Michelle Obama"]) >= 2, "gold.txt phải hỗ trợ nhiều đáp án qua dấu |"


def test_wives_and_gold_line_up():
    wives = load_wives(DATA / "wives.txt")
    gold = load_gold(DATA / "gold.txt")
    assert set(wives) == set(gold), "wives.txt và gold.txt không khớp"


def test_ner_extraction():
    text = "Visit <LOCATION>Paris</LOCATION> and see <PERSON>Gustave Eiffel</PERSON>'s tower."
    assert extract_entities(text, "LOCATION") == ["Paris"]
    assert extract_entities(text, "PERSON") == ["Gustave Eiffel"]
    assert extract_entities(text, "ORGANIZATION") == []


def test_bolded_extraction():
    assert extract_bolded("The <em>Eiffel Tower</em> is tall.") == ["Eiffel Tower"]


def test_google_results_parse():
    g = Googling()
    queries = g.process_queries(DATA / "googleResults_tagged.txt")
    assert len(queries) == 10
    assert all(len(v) >= 9 for v in queries.values())
    # Đề: 'ngoại trừ truy vấn Saint Basil's Cathedral chỉ có 9 kết quả'
    assert len(queries["saint basil's cathedral"]) == 9


def test_landmarks_parse_multiple_cities():
    lm = load_landmarks(DATA / "landmarks.txt")
    cities, countries = lm["statue of liberty"]
    assert len(cities) >= 2, "phải hỗ trợ nhiều thành phố hợp lệ qua dấu /"
    assert countries == ["new york"]


def test_us_state_gazetteer():
    assert "california" in US_STATES
    assert "france" not in US_STATES


def test_empty_location_is_not_a_guess():
    assert not Location().is_guess
    assert Location(city="Paris").is_guess


# --- phần bạn cài ---------------------------------------------------------


def test_infobox_mode_finds_schwarzenegger():
    qa = WikiQA()
    wives = load_wives(DATA / "wives.txt")
    try:
        answers = qa.process_file(DATA / "small-wiki.xml", wives, True)
    except NotImplementedError:
        pytest.skip("process_file chưa cài")
    assert answers.get("Maria Shriver") == "Arnold Schwarzenegger"


def test_text_mode_finds_matura():
    """Ví dụ nguyên văn trong đề:
    'Ingrid Selberg is married to playwright [[Mustapha Matura]].'
    Chú ý từ đệm 'playwright' giữa 'to' và tên."""
    qa = WikiQA()
    wives = load_wives(DATA / "wives.txt")
    try:
        answers = qa.process_file(DATA / "small-wiki.xml", wives, False)
    except NotImplementedError:
        pytest.skip("process_file chưa cài")
    assert answers.get("Ingrid Selberg") == "Mustapha Matura"


def test_every_wife_gets_a_key():
    """Người vợ không tìm được phải có giá trị NO_ANSWER, không được thiếu key."""
    qa = WikiQA()
    wives = load_wives(DATA / "wives.txt")
    try:
        answers = qa.process_file(DATA / "small-wiki.xml", wives, True)
    except NotImplementedError:
        pytest.skip("process_file chưa cài")
    assert set(answers) == set(wives)


def test_guess_location_returns_a_location():
    g = Googling()
    queries = g.process_queries(DATA / "googleResults_tagged.txt")
    try:
        loc = g.guess_location(queries["eiffel tower"])
    except NotImplementedError:
        pytest.skip("guess_location chưa cài")
    assert isinstance(loc, Location)
