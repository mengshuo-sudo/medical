from fastapi import APIRouter

from app.core.response import success_response

router = APIRouter(prefix="/health", tags=["健康检查"])


@router.get("")
def health_check():
    return success_response(data={"status": "ok"}, msg="服务运行正常")
