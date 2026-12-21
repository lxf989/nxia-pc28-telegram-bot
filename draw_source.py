import os
import aiohttp

API_URL = os.getenv("PC28_API_URL", "").strip()

async def fetch_latest_draw():
    """
    Generic JSON adapter. Configure PC28_API_URL to an API you are authorized to use.
    Expected JSON examples:
      {"period":"123456","numbers":[3,5,8],"time":"2026-12-21 12:00:00"}
    or {"data":{"period":"123456","numbers":[3,5,8],"time":"..."}}
    The exact mapping may need adjustment to match your provider's API response.
    """
    if not API_URL:
        raise RuntimeError("尚未设置 PC28_API_URL")
    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(API_URL) as response:
            response.raise_for_status()
            payload = await response.json(content_type=None)

    if isinstance(payload, dict) and isinstance(payload.get("data"), dict):
        payload = payload["data"]
    if not isinstance(payload, dict):
        raise ValueError("API 返回格式不是 JSON 对象")

    period = payload.get("period") or payload.get("issue") or payload.get("期号")
    numbers = payload.get("numbers") or payload.get("result") or payload.get("开奖结果")
    draw_time = payload.get("time") or payload.get("draw_time") or payload.get("开奖时间") or ""

    if isinstance(numbers, str):
        cleaned = numbers.replace("+", ",").replace(" ", ",")
        numbers = [part for part in cleaned.split(",") if part]
    if not period or not isinstance(numbers, (list, tuple)) or len(numbers) != 3:
        raise ValueError("无法识别 API 字段；需要期号和三个开奖号码")
    numbers = [int(n) for n in numbers]
    if any(n < 0 or n > 9 for n in numbers):
        raise ValueError("开奖号码必须是 0 至 9 的数字")
    total = sum(numbers)
    return str(period), numbers, total, str(draw_time)
