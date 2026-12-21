import os
import requests

API_URL = os.getenv(
    "PC28_API_URL",
    "https://pc28fa.cc/api/kj.json"
)


def parse_numbers(value):
    if isinstance(value, (list, tuple)):
        try:
            nums = [int(x) for x in value]
        except (ValueError, TypeError):
            return None

    elif isinstance(value, str):
        value = value.strip()

        if "+" not in value and "," not in value:
            return None

        value = value.replace("=", "")
        value = value.replace("+", ",")
        parts = value.split(",")

        try:
            nums = [int(x.strip()) for x in parts]
        except (ValueError, TypeError):
            return None

    else:
        return None

    if len(nums) != 3:
        return None

    if any(x < 0 or x > 9 for x in nums):
        return None

    return nums


def fetch_draws(limit=10):
    try:
        limit = min(max(int(limit), 1), 100)

        response = requests.get(
            API_URL,
            params={"nbr": limit},
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        response.raise_for_status()
        result = response.json()

        if isinstance(result, list):
            records = result

        elif isinstance(result, dict):
            records = (
                result.get("data")
                or result.get("items")
                or []
            )

        else:
            return []

        if isinstance(records, dict):
            records = [records]

        if not isinstance(records, list):
            return []

        draws = []

        for item in records:
            if not isinstance(item, dict):
                continue

            period = (
                item.get("issue")
                or item.get("period")
                or item.get("expect")
                or item.get("nbr")
            )

            number = (
                item.get("number")
                or item.get("numbers")
                or item.get("balls")
                or item.get("code")
            )

            nums = parse_numbers(number)

            if nums is None:
                print("跳过无法识别的开奖数据：", item)
                continue

            draw_time = (
                item.get("time")
                or item.get("draw_time")
                or item.get("date")
                or ""
            )

            if not period:
                continue

            draws.append({
                "period": str(period),
                "numbers": nums,
                "total": sum(nums),
                "time": str(draw_time)
            })

        return draws[:limit]

    except Exception as e:
        print("开奖接口获取失败：", e)
        return []


def get_latest_draw():
    draws = fetch_draws(1)
    return draws[0] if draws else None


def get_draw_history(limit=10):
    return fetch_draws(limit)