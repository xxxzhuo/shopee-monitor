# 虾皮订单监控 + 比价工作流 - Cron 定时任务配置

## 📋 任务说明

**任务名称：** 虾皮订单监控比价  
**执行频率：** 每 5 分钟  
**工作时间：** 09:00 - 23:00  
**时区：** Asia/Shanghai

---

## ⏰ Cron 表达式

### 方案 A：系统 Cron（推荐）

```bash
# 每 5 分钟执行一次（工作时间 9:00-23:00）
*/5 9-23 * * * /usr/bin/python3 ~/.openclaw/workspace/skills/shopee-monitor/workflow.py >> ~/.shopee-monitor/cron.log 2>&1
```

### 方案 B：OpenClaw Cron（需要配置）

```json
{
  "id": "shopee-price-monitor",
  "name": "虾皮订单监控比价",
  "schedule": "*/5 9-23 * * *",
  "timezone": "Asia/Shanghai",
  "command": "python3 ~/.openclaw/workspace/skills/shopee-monitor/workflow.py",
  "enabled": true
}
```

---

## 🔧 安装步骤

### 1. 测试脚本

首先测试脚本是否能正常运行：

```bash
cd ~/.openclaw/workspace/skills/shopee-monitor
python3 workflow.py --test
```

预期输出：
```
🦞 虾皮订单监控开始
==================================================
🌐 正在访问虾皮卖家中心...
📋 正在解析订单列表...
...
✅ 工作流执行完成
```

### 2. 创建日志目录

```bash
mkdir -p ~/.shopee-monitor
touch ~/.shopee-monitor/cron.log
```

### 3. 配置 Cron

编辑 crontab：

```bash
crontab -e
```

添加以下行：

```bash
# 虾皮订单监控比价 - 每 5 分钟
*/5 9-23 * * * /usr/bin/python3 /Users/mac/.openclaw/workspace/skills/shopee-monitor/workflow.py >> /Users/mac/.shopee-monitor/cron.log 2>&1
```

**注意：** 路径需要替换为实际路径

### 4. 验证 Cron

查看已配置的 Cron 任务：

```bash
crontab -l
```

查看 Cron 日志：

```bash
tail -f ~/.shopee-monitor/cron.log
```

---

## 📊 监控与调试

### 查看执行历史

```bash
# 查看最近的执行日志
tail -n 100 ~/.shopee-monitor/cron.log

# 查看今天的日志
grep $(date +%Y-%m-%d) ~/.shopee-monitor/cron.log
```

### 常见问题

**1. 脚本未执行**
```bash
# 检查 Cron 服务状态
sudo systemctl status cron  # Linux
sudo launchctl list | grep cron  # macOS

# 重启 Cron 服务
sudo systemctl restart cron  # Linux
sudo launchctl unload -w /System/Library/LaunchDaemons/cron.plist  # macOS
sudo launchctl load -w /System/Library/LaunchDaemons/cron.plist
```

**2. 权限问题**
```bash
# 确保脚本可执行
chmod +x ~/.openclaw/workspace/skills/shopee-monitor/workflow.py

# 确保 Python 路径正确
which python3
```

**3. 环境变量问题**
在 crontab 中添加环境变量：

```bash
# 在 crontab 文件顶部添加
SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin
PYTHONIOENCODING=utf-8

# 然后添加任务
*/5 9-23 * * * /usr/bin/python3 /path/to/workflow.py
```

---

## 📁 文件结构

```
~/.openclaw/workspace/skills/shopee-monitor/
├── workflow.py            # 主工作流脚本 ✅
├── product_parser.py      # 商品名解析引擎 ✅
├── shopee_monitor.py      # 虾皮订单监控器 ✅
├── price_comparator.py    # 价格比较引擎 ✅
├── config.json            # 配置文件 ✅
├── temp/                  # 临时文件目录
├── processed_orders.json  # 已处理订单记录（自动生成）
└── README.md              # 本文档

~/.shopee-monitor/
├── cron.log               # Cron 执行日志
├── workflow.log           # 工作流日志
└── orders/                # 订单数据（按日期保存）
    ├── orders_2026-03-18.json
    └── ...
```

---

## 🚀 启动/停止

### 手动执行一次

```bash
cd ~/.openclaw/workspace/skills/shopee-monitor
python3 workflow.py
```

### 持续监控模式（守护进程）

```bash
python3 workflow.py --continuous
```

### 测试模式

```bash
python3 workflow.py --test
```

### 停止 Cron

```bash
crontab -e
# 注释掉或删除对应的行
# */5 9-23 * * * /usr/bin/python3 /path/to/workflow.py
```

---

## 📝 配置说明

### config.json 关键字段

```json
{
  "workflow": {
    "interval_seconds": 300,        // 检查间隔（秒）
    "working_hours": {              // 工作时间
      "start": 9,                   // 开始时间（小时）
      "end": 23                     // 结束时间（小时）
    }
  },
  "search": {
    "taobao": {
      "enabled": true,              // 是否启用淘宝搜索
      "mall_only": false,           // 仅天猫
      "result_limit": 10            // 结果数量
    },
    "xianyu": {
      "enabled": true,              // 是否启用闲鱼搜索
      "personal_only": true,        // 仅个人闲置
      "exclude_merchants": true     // 排除商家
    }
  },
  "notification": {
    "wecom": {
      "enabled": true,              // 是否启用企业微信通知
      "send_interval_ms": 1500      // 消息发送间隔
    }
  },
  "sheet": {
    "enabled": false,               // 是否启用微盘表格更新
    "app_token": "",                // 微盘 app_token
    "table_id": ""                  // 微盘 table_id
  }
}
```

---

## ⚠️ 注意事项

### 1. 浏览器登录状态
- 工作流依赖 `chrome-relay` 复用浏览器登录状态
- 确保 Chrome 浏览器已安装 OpenClaw Browser Relay 扩展
- 定期（每周）确认虾皮和淘宝登录状态正常

### 2. 频率控制
- 每 5 分钟检查一次，避免过于频繁
- 工作时间外自动跳过（23:00-09:00）
- 单次搜索间隔 1.5 秒，模拟人类行为

### 3. 资源占用
- 每次执行约 30-60 秒
- 浏览器自动化会占用一定内存
- 建议在服务器或常开设备上运行

### 4. 异常处理
- 遇到验证码时暂停并通知用户
- 网络超时自动重试（最多 3 次）
- 解析失败跳过该订单，继续处理其他订单

---

## 📈 后续优化

### Phase 1: 基础功能（已完成 ✅）
- [x] 商品名解析引擎
- [x] 淘宝搜索技能
- [x] 闲鱼搜索技能（已有）
- [x] 虾皮订单监控器
- [x] 价格比较引擎
- [x] 主工作流脚本
- [x] 配置文件

### Phase 2: 通知与记录（待开发 ⏳）
- [ ] 企业微信通知模块
- [ ] 微盘表格更新模块
- [ ] Cron 定时任务配置

### Phase 3: 优化与监控（计划 📋）
- [ ] 日志轮转
- [ ] 异常告警
- [ ] 性能优化
- [ ] 数据统计面板

---

## 🔗 相关文档

- 工作流文档：`memory/workflows/shopee-price-comparison.md`
- 淘宝搜索技能：`skills/taobao-search/SKILL.md`
- 闲鱼搜索技能：`skills/xianyu-search/SKILL.md`
- 日常日志：`memory/2026-03-18.md`

---

_此文档于 2026-03-18 创建，持续更新中。_
