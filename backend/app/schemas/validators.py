import re


PHONE_REGEX = re.compile(r"^\d{11}$")
ID_CARD_REGEX = re.compile(r"^\d{17}[\dXx]$")


def validate_phone(value: str) -> str:
    value = value.strip()
    if not PHONE_REGEX.match(value):
        raise ValueError("手机号格式错误")
    return value


def validate_id_card(value: str) -> str:
    value = value.strip()
    if not ID_CARD_REGEX.match(value):
        raise ValueError("身份证格式错误")
    return value
