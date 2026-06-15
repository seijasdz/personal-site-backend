from modules.blog.domain.services.reading_time_calculator import ReadingTimeCalculator


def test_reading_time_returns_zero_for_empty_content() -> None:
    calculator = ReadingTimeCalculator()

    assert calculator.calculate("") == 0
    assert calculator.calculate("   ") == 0


def test_reading_time_returns_one_for_short_content() -> None:
    calculator = ReadingTimeCalculator()

    assert calculator.calculate("Hello world") == 1


def test_reading_time_scales_with_word_count() -> None:
    calculator = ReadingTimeCalculator()
    words = " ".join(f"word{i}" for i in range(400))

    assert calculator.calculate(words) == 2
