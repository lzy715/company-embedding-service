import re


MULTI_SPACE_RE = re.compile(r"\s+")


SUFFIX_PATTERNS = [
    ("有限责任公司", "有限公司"),
    ("股份有限责任公司", "股份有限公司"),
]


def normalize_company_name(text: str) -> str:
    if not text:
        return ""
    value = text.strip()
    value = value.replace("（", "(").replace("）", ")")
    value = value.replace("【", "[").replace("】", "]")
    value = value.replace("，", ",").replace("。", ".")
    value = MULTI_SPACE_RE.sub(" ", value)
    for old, new in SUFFIX_PATTERNS:
        value = value.replace(old, new)
    return value
