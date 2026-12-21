import os
import aiohttp

API_URL = os.getenv("PC28_API_URL", "").strip()

async def fetch_latest_draw():
    """
    Configure PC28_API_URL to a trusted provider endpoint.
    Expected JSON shape (adapt this function to the provider's documented response):
      {
        "period": "123456",
        "numbers": [3, 5, 8],
        "time": "2026-12-21 16:00:00"
      }
    This starter intentionally does not assume an undocumented API schema.
    """
    if not API_URL:
        return None
    timeout = aiohttp.ClientTimeout(total=12)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(API_URL) as resp:
            resp.raise_for_status()
            data = await resp.json(content_type=None)

    period = data.get("period") or data.get("issue") or data.get("expect")
    numbers = data.get("numbers") or data.get("openCode")
    source_time = data.get("time") or data.get("openTime") or "来源未提供时间"

    if isinstance(numbers, str):
        sep = "," if "," in numbers else "+"
        numbers = [int(x.strip()) for x in numbers.split(sep) if x.strip()]
    if not period or not isinstance(numbers, list) or len(numbers) != 3:
        raise ValueError("API返回格式不符合要求；请按接口文档映射期号和三个号码")
    numbers = [int(x) for x in numbers]
    if any(n < 0 or n > 9 for n in numbers):
        raise ValueError("号码必须为0至9")
    return {"period": str(period), "numbers": numbers, "source_time": str(source_time)}
