from database import create_bet, get_user_bets, get_user
from odds import get_odds


SUPPORTED_BETS = {
    "大", "小", "单", "双",
    "大单", "大双", "小单", "小双",
    "对子", "豹子", "极值", "虎", "龙"
}


def place_bet(user_id, period, bet_type, bet_value, amount):

    if not isinstance(amount, int) or amount <= 0:
        return False, "积分必须是正整数。"

    if bet_type not in SUPPORTED_BETS:
        return False, "暂不支持该玩法。"

    if bet_value != bet_type:
        return False, "下注内容与玩法不一致。"

    odds = get_odds(bet_type)

    if odds is None:
        return False, "该玩法暂未配置赔率。"

    user = get_user(user_id)

    if not user:
        return False, "请先发送 /start 注册。"

    if user["points"] < amount:
        return False, "娱乐虚拟积分不足。"

    success = create_bet(
        user_id=user_id,
        period=period,
        bet_type=bet_type,
        bet_value=bet_value,
        amount=amount,
        odds=odds
    )

    if not success:
        return False, "下注失败，请检查积分。"

    return True, (
        "✅ 娱乐模拟下注成功\n\n"
        f"期号：{period}\n"
        f"玩法：{bet_type}\n"
        f"内容：{bet_value}\n"
        f"积分：{amount}\n"
        f"赔率：{odds}\n\n"
        "仅使用无现金价值的娱乐虚拟积分。"
    )


def get_bet_history(user_id, limit=20):

    bets = get_user_bets(user_id, limit)

    if not bets:
        return "暂无模拟下注记录。"

    lines = ["📋 我的模拟下注记录"]

    for bet in bets:
        status = {
            "pending": "待开奖",
            "won": "已中奖",
            "lost": "未中奖"
        }.get(bet["status"], bet["status"])

        lines.append(
            f"\n期号：{bet['period']}\n"
            f"玩法：{bet['bet_type']}\n"
            f"积分：{bet['amount']}\n"
            f"赔率：{bet['odds']}\n"
            f"状态：{status}\n"
            f"返还：{bet['payout']}积分"
        )

    return "\n".join(lines)