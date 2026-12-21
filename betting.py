# betting.py

from database import create_bet, get_user_bets, get_user
from odds import get_odds


def place_bet(user_id, period, bet_type, bet_value, amount):

    if not isinstance(amount, int) or amount <= 0:
        return False, "下注积分必须是正整数。"

    odds = get_odds(bet_type)

    if odds is None:
        return False, "暂不支持这个玩法。"

    user = get_user(user_id)

    if not user:
        return False, "请先进入机器人注册。"

    if user["points"] < amount:
        return False, "虚拟积分不足。"

    success = create_bet(
        user_id=user_id,
        period=period,
        bet_type=bet_type,
        bet_value=bet_value,
        amount=amount,
        odds=odds
    )

    if not success:
        return False, "下注失败，请检查积分余额。"

    return True, (
        f"模拟下注成功！\n"
        f"期号：{period}\n"
        f"玩法：{bet_type}\n"
        f"内容：{bet_value}\n"
        f"下注积分：{amount}\n"
        f"赔率：{odds}\n"
        f"注意：仅供娱乐模拟，不涉及现金。"
    )


def get_bet_history(user_id, limit=20):

    bets = get_user_bets(user_id, limit)

    if not bets:
        return "暂无模拟下注记录。"

    lines = ["📋 我的下注记录"]

    for bet in bets:
        status = {
            "pending": "待开奖",
            "won": "已中奖",
            "lost": "未中奖"
        }.get(bet["status"], bet["status"])

        lines.append(
            f"\n期号：{bet['period']}\n"
            f"玩法：{bet['bet_type']}\n"
            f"下注：{bet['amount']}积分\n"
            f"赔率：{bet['odds']}\n"
            f"结果：{status}\n"
            f"返还：{bet['payout']}积分"
        )

    return "\n".join(lines)
