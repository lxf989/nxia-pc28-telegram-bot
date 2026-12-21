from database import connect


def check_win(bet_type, bet_value, numbers):
    total = sum(numbers)

    big = 14 <= total <= 27
    small = 0 <= total <= 13
    odd = total % 2 == 1
    even = total % 2 == 0

    rules = {
        "大": big,
        "小": small,
        "单": odd,
        "双": even,
        "大单": big and odd,
        "大双": big and even,
        "小单": small and odd,
        "小双": small and even,
        "对子": len(set(numbers)) == 2,
        "豹子": len(set(numbers)) == 1,
        "极值": total in (0, 27),
        "虎": numbers[0] > numbers[2],
        "龙": numbers[0] < numbers[2],
    }

    # 只处理已经明确的玩法
    # 未确认规则的玩法不自动结算
    return rules.get(bet_type)


def settle_period(period, numbers):
    results = []

    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")

        bets = conn.execute("""
            SELECT * FROM bets
            WHERE period = ?
            AND status = 'pending'
        """, (str(period),)).fetchall()

        for bet in bets:
            won = check_win(
                bet["bet_type"],
                bet["bet_value"],
                numbers
            )

            # 未确认的玩法保留待结算状态
            if won is None:
                continue

            payout = 0

            if won:
                payout = int(
                    bet["amount"] * bet["odds"]
                )

            cursor = conn.execute("""
                UPDATE bets
                SET status = ?, payout = ?
                WHERE id = ?
                AND status = 'pending'
            """, (
                "won" if won else "lost",
                payout,
                bet["id"]
            ))

            if cursor.rowcount != 1:
                continue

            if payout > 0:
                conn.execute("""
                    UPDATE users
                    SET points = points + ?
                    WHERE user_id = ?
                """, (
                    payout,
                    bet["user_id"]
                ))

            results.append({
                "user_id": bet["user_id"],
                "bet_type": bet["bet_type"],
                "amount": bet["amount"],
                "won": won,
                "payout": payout
            })

    return results