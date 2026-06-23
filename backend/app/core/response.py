def success_response(data=None, msg: str = "操作成功") -> dict:
    return {"code": 0, "msg": msg, "data": data if data is not None else {}}


def error_response(code: int, msg: str, data=None) -> dict:
    return {"code": code, "msg": msg, "data": data if data is not None else {}}
