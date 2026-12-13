from typing import NotRequired, TypedDict


class Error(TypedDict):
    original: str
    correction: str
    explanation: str
    category: str              # one of storage.ERROR_CATEGORIES
    severity: NotRequired[str]


