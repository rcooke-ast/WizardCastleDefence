"""Numbers and facts in words, always said the same way.

Numbers are written out in words before they are spoken, so every
voice says them the British way, as children in England hear them at
school: "one hundred and forty-four", never "one hundred forty-four"
(Stage 3, Query 1). The sign × is always spoken as "times".
"""

ONES = (
    'zero',
    'one',
    'two',
    'three',
    'four',
    'five',
    'six',
    'seven',
    'eight',
    'nine',
    'ten',
    'eleven',
    'twelve',
    'thirteen',
    'fourteen',
    'fifteen',
    'sixteen',
    'seventeen',
    'eighteen',
    'nineteen',
)
TENS = (
    '',
    '',
    'twenty',
    'thirty',
    'forty',
    'fifty',
    'sixty',
    'seventy',
    'eighty',
    'ninety',
)
LARGEST = 999


def number_words(number: int) -> str:
    """A number from 0 to 999 in words, the British way."""
    if not 0 <= number <= LARGEST:
        raise ValueError(f'{number} is not from 0 to {LARGEST}.')
    if number < 20:
        return ONES[number]
    if number < 100:
        tens, ones = divmod(number, 10)
        return TENS[tens] + (f'-{ONES[ones]}' if ones else '')
    hundreds, rest = divmod(number, 100)
    words = f'{ONES[hundreds]} hundred'
    return f'{words} and {number_words(rest)}' if rest else words


def counting_words(step: int) -> str:
    """What counting up in ``step`` is called: "ones", "sixes"."""
    word = number_words(step)
    return f'{word}es' if word.endswith('x') else f'{word}s'


def question_words(first: int, second: int) -> str:
    """A question, as it is spoken: "six times seven"."""
    return f'{number_words(first)} times {number_words(second)}'


def answer_words(first: int, second: int) -> str:
    """An answer, as it is spoken: "six times seven is forty-two"."""
    answer = number_words(first * second)
    return f'{question_words(first, second)} is {answer}'


def joined(items: list[str]) -> str:
    """A list the way it is said: "6 and 3", or "1, 0, and 8"."""
    if len(items) < 3:
        return ' and '.join(items)
    return ', '.join(items[:-1]) + ', and ' + items[-1]


def digits_words(number: int) -> str:
    """A number's digits, one at a time, in their order: "six and
    three" for 63."""
    return joined([ONES[int(digit)] for digit in str(number)])


def groups_words(first: int, second: int) -> str:
    """The start of an explanation: "six groups of seven sparks"."""
    groups = 'group' if first == 1 else 'groups'
    sparks = 'spark' if second == 1 else 'sparks'
    return f'{number_words(first)} {groups} of {number_words(second)} {sparks}'
