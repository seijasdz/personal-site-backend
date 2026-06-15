import math
import re


class ReadingTimeCalculator:
    _WORDS_PER_MINUTE = 200
    _WORD_PATTERN = re.compile(r"\S+")

    def calculate(self, content: str) -> int:
        stripped = content.strip()
        if not stripped:
            return 0

        word_count = len(self._WORD_PATTERN.findall(stripped))
        if word_count == 0:
            return 1

        return max(1, math.ceil(word_count / self._WORDS_PER_MINUTE))
