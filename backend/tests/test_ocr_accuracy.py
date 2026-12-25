"""Small made-up examples whose scores can be worked out by hand."""

import pytest
from ocr_accuracy import main, normalise, score_page, section_numbers


def numbers_in(text):
    return [text[start:end] for start, end in section_numbers(text)]


def test_identical_text_has_no_errors():
    score = score_page("दफा ५ को सट्टा", "दफा ५ को सट्टा")
    assert (score.cer, score.wer, score.wrong_numbers) == (0, 0, [])


@pytest.mark.parametrize(
    ("ocr", "character_errors", "word_errors"),
    [
        ("abcd efgh", 0, 0),
        ("abxd efgh", 1, 1),  # one wrong
        ("abd efgh", 1, 1),  # one missing
        ("abcd efgh i", 2, 1),  # a space and a letter extra
        ("abcdefgh", 1, 2),  # a lost space spoils both words
        ("", 9, 2),
    ],
)
def test_known_error_counts(ocr, character_errors, word_errors):
    score = score_page("abcd efgh", ocr)
    assert (score.characters, score.words) == (9, 2)
    assert (score.character_errors, score.word_errors) == (character_errors, word_errors)
    assert score.cer == pytest.approx(character_errors / 9)
    assert score.wer == pytest.approx(word_errors / 2)


def test_vowel_signs_count_as_characters():
    # को is two code points, so one wrong sign is one error out of two
    assert score_page("को", "के").cer == 0.5


def test_rate_can_be_above_one():
    assert score_page("a", "abcd").cer == 3


def test_ignored_differences():
    assert normalise("  “क”\n\n‘ख’\tग\u200d्\u200cघ ") == "\"क\" 'ख' ग्घ"


def test_differences_that_still_count():
    assert score_page('"क"', "'क'").character_errors == 2
    assert score_page("क।", "क|").character_errors == 1
    assert score_page("५", "5").character_errors == 1


def test_section_numbers_that_are_found():
    assert numbers_in("दफा ५, ६ र ७ख को उपदफा (२) को खण्ड (क)") == ["५", "६", "७ख", "२", "क"]
    assert numbers_in("“(९क) देहाय ३ज. बमोजिम ७८. खारेज") == ["९क", "३ज", "७८"]
    assert numbers_in("दफा ५को") == ["५"]


def test_other_numbers_are_not_section_numbers():
    assert numbers_in("संवत् २०८२ सालको ऐन नं. ६ रु. ५०० (२०७४) पृष्ठ २९") == []


@pytest.mark.parametrize(
    ("typed", "ocr", "wrong"),
    [
        ("दफा ५६ को", "दफा ५१६ को", [("५६", "५१६")]),
        ("दफा ५६ को", "दफा ५६१ को", [("५६", "५६१")]),
        ("दफा ५६ को", "दफा १५६ को", [("५६", "१५६")]),
        ("दफा ५६ को", "दफा ५ को", [("५६", "५")]),
        ("दफा ३ख को", "दफा उख को", [("३ख", "उख")]),
        ("दफा ५ र ६ को", "दफा ५ र ९ को", [("६", "९")]),
        ("दफा ५ को", "दफा को", [("५", "")]),
        ("दफा ५ को", "दफ़ा 5.- को", []),  # same provision, so not a wrong number
        ("दफा ५ को शब्द", "दफा ५ को शव्द", []),
    ],
)
def test_wrong_section_numbers(typed, ocr, wrong):
    found = score_page(typed, ocr).wrong_numbers
    assert [(a, b.strip(" .-")) for a, b in found] == wrong


def write_pages(tmp_path, ocr):
    typed = tmp_path / "typed"
    typed.mkdir()
    (typed / "act_page_02.txt").write_text("दफा ५", encoding="utf-8")
    (typed / "act_page_10.txt").write_text("abcdefghijklmno", encoding="utf-8")
    (typed / "README.txt").write_text("not a typed page", encoding="utf-8")
    model = tmp_path / "model.txt"
    model.write_text(ocr, encoding="utf-8")
    return [str(model), "--typed-dir", str(typed)]


def test_command_scores_only_typed_pages_and_adds_them_up(tmp_path, capsys):
    ocr = "=== page 2 ===\nदफा ६\n\n=== page 3 ===\nskip\n\n=== page 10 ===\nabcdefghijklmno\n"
    assert main(write_pages(tmp_path, ocr)) == 0
    printed = capsys.readouterr().out
    assert "| model | 2 | 5 | 20.00% | 50.00% | 1 of 1 |" in printed
    assert "| model | 10 | 15 | 0.00% | 0.00% | 0 of 0 |" in printed
    # 1 error in 20 characters, not the average of 20% and 0%
    assert "| model | all | 20 | 5.00% | 33.33% | 1 of 1 |" in printed
    assert "model, page 2: ५ read as ६" in printed


def test_missing_ocr_page_is_an_error(tmp_path, capsys):
    assert main(write_pages(tmp_path, "=== page 2 ===\nदफा ५\n")) == 1
    assert "has no page 10" in capsys.readouterr().err


def test_no_typed_pages_is_an_error(tmp_path, capsys):
    assert main([str(tmp_path / "model.txt"), "--typed-dir", str(tmp_path)]) == 1
    assert "no typed pages" in capsys.readouterr().err
