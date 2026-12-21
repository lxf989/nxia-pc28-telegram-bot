# PC28 Telegram 查询机器人（v2）

## 已包含
- `/start` 首页和底部按钮菜单
- 最新开奖、最近10期开奖历史、指定期号查询、基础开奖统计
- 个人资料
- 管理员查看注册用户数量、查询用户、手动同步开奖
- 人工充值、人工提现、联系管理员按钮：统一跳转到 `https://t.me/kpilx`

## 重要说明
本项目是开奖信息查询和管理员联系入口，不包含投注、博彩资金余额、真实充值/提现处理或上下分账务功能。

## FadeHost 配置
Repository URL:
`https://github.com/lxf989/nxia-pc28-telegram-bot.git`

Branch:
`main`

Build Command:
`pip install -r requirements.txt`

Start Command:
`python bot.py`

环境变量：
- `TELEGRAM_BOT_TOKEN`：BotFather 提供的机器人 Token
- `ADMIN_IDS`：管理员的 Telegram 数字 ID，可填多个并用英文逗号分隔
- `ADMIN_CONTACT`：默认 `https://t.me/kpilx`
- `PC28_API_URL`：你有权使用的开奖 JSON API 地址；暂时没有可留空，但开奖查询不会有数据

## API 数据格式
默认适配以下 JSON：
`{"period":"123456","numbers":[3,5,8],"time":"2026-12-21 12:00:00"}`

也支持外层包一层 `data` 对象。其他 API 格式需要按实际返回字段调整 `draw_source.py`。

## 管理员命令
- `/users`
- `/user 用户ID`
- `/sync`

请勿把 Bot Token 发给他人或贴到公开仓库。
