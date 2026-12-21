# draw_source.py

import requests

API_URL = "https://pc28fa.cc/api/kj.json?nbr=10"


def fetch_draws(limit=10):
    try:
        response = requests.get(
            API_URL,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        result = response.json()

        if isinstance(result, list):
            records = result
        elif isinstance(result, dict):
            records = result.get("data", [])

            if isinstance(records, dict):
                records = [records]
        else:
            return []

        draws = []

        for item in records[:limit]:
            if not isinstance(item, dict):
                continue

            period = (
                item.get("issue")
                or item.get("period")
                or item.get("expect")
            )

            number = (
                item.get("number")
                or item.get("numbers")
                or item.get("code")
            )

            draw_time = (
                item.get("time")
                or item.get("draw_time")
                or ""
            )

            if isinstance(number, str):
                number = number.replace("+", ",")
                number = number.split(",")

            if not isinstance(number, (list, tuple)):
                continue

            try:
                nums = [int(x) for x in number]
            except (ValueError, TypeError):
                continue

            if len(nums) != 3:
                continue

            if any(x < 0 or x > 9 for x in nums):
                continue

            draws.append({
                "period": str(period or ""),
                "numbers": nums,
                "total": sum(nums),
                "time": str(draw_time)
            })

        return draws

    except Exception as e:
        print("开奖接口获取失败：", e)
        return []


def get_latest_draw():
    draws = fetch_draws(1)
    return draws[0] if draws else None


def get_draw_history(limit=10):
    return fetch_draws(limit)