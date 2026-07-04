from pacific_ocr.evaluation.metrics import character_error_rate, word_error_rate


def test_perfect_match_has_zero_error() -> None:
    assert character_error_rate("Bula vinaka", "Bula vinaka").error_rate == 0
    assert word_error_rate("Bula vinaka", "Bula vinaka").error_rate == 0


def test_one_word_substitution_is_counted() -> None:
    result = word_error_rate("Bula vinaka", "Bula marama")
    assert result.edit_distance == 1
    assert result.reference_units == 2
