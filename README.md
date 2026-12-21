# PC28 Telegram 娱乐模拟机器人

## 功能

- 玩家菜单
- 管理员身份识别
- 最新开奖查询
- 开奖历史查询
- 期号查询
- 开奖大小单双统计
- 玩法赔率展示
- 娱乐虚拟积分
- 模拟下注
- 开奖自动结算
- 下注记录查询
- 管理员增加或扣除虚拟积分
- 玩家列表及统计
- 联系管理员

## 管理员

默认管理员 ID：

8957110767

管理员用户名：

@kpilx

## 机器人命令

/start - 启动机器人

/period 期号 - 查询指定期号

/bet 期号 玩法 内容 积分 - 模拟下注

/addpoints 玩家ID 数量 - 增加虚拟积分

/delpoints 玩家ID 数量 - 扣除虚拟积分

## FadeHost 配置

Build Command:

pip install -r requirements.txt

Start Command:

python bot.py

## 环境变量

TELEGRAM_BOT_TOKEN=机器人Token

ADMIN_IDS=8957110767

PC28_API_URL=https://pc28fa.cc/api/kj.json?nbr=10

## 注意

本项目仅用于娱乐模拟。

积分没有现金价值，不可兑换现金、转让或提现。

人工充值及提现按钮仅用于联系管理员，不处理资金交易。