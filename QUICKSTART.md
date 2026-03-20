# 🦞 虾皮比价工作流 - 快速上手指南

## 📋 5 分钟快速开始

### 前置条件（2 分钟）

**1. 确认 Python 环境**
```bash
python3 --version
# 应输出：Python 3.8+
```

**2. 确认浏览器扩展**
- 打开 Chrome 浏览器
- 访问 `chrome://extensions/`
- 确认 **OpenClaw Browser Relay** 已启用

**3. 登录账号**
- 访问 https://seller.shopee.com.cn 并登录虾皮卖家账号
- 访问 https://www.taobao.com 并登录淘宝买家账号
- 访问 https://www.goofish.com 并登录闲鱼账号

---

### 安装步骤（3 分钟）

**步骤 1: 测试模块**
```bash
cd ~/.openclaw/workspace/skills/shopee-monitor
python3 test_workflow.py
```

预期输出：
```
✅ 所有测试通过！工作流已准备就绪
```

**步骤 2: 安装 Cron（可选）**

自动安装定时任务：
```bash
bash install-cron.sh
```

手动安装：
```bash
crontab -e
# 添加以下行
*/5 9-23 * * * /usr/bin/python3 ~/.openclaw/workspace/skills/shopee-monitor/workflow.py >> ~/.shopee-monitor/cron.log 2>&1
```

**步骤 3: 发送测试通知**
```bash
python3 wecom_notifier.py --test
```

---

## 🚀 使用方式

### 方式 1: 手动执行（测试用）

```bash
# 测试模式（使用模拟数据）
python3 workflow.py --test

# 实际执行（需要登录状态）
python3 workflow.py
```

### 方式 2: 持续监控（守护进程）

```bash
# 前台运行
python3 workflow.py --continuous

# 后台运行
nohup python3 workflow.py --continuous > ~/.shopee-monitor/workflow.log 2>&1 &

# 查看进程
ps aux | grep workflow.py

# 停止进程
pkill -f "workflow.py --continuous"
```

### 方式 3: Cron 定时任务（推荐）

已安装后自动每 5 分钟执行：
```bash
# 查看 Cron 状态
crontab -l | grep 虾皮

# 查看执行日志
tail -f ~/.shopee-monitor/cron.log
```

---

## 📊 预期效果

### 企业微信收到消息示例

```
🦞 比价提醒 - 金士顿 DDR5 16G 6000

### 💰 最低价：¥650.00（🐟 闲鱼）
商品：金士顿 DDR5 16G 6000 台式机内存 全新未拆封
卖家：个人卖家
地区：广东
链接：https://www.goofish.com/item?id=xxx

### 📊 TOP 3 比价
| 平台 | 价格 | 商品 | 卖家 |
|------|------|------|------|
| 1 | 🐟 闲鱼 | ¥650.00 | 全新未拆封 | 个人卖家 |
| 2 | 🍑 淘宝 | ¥699.00 | 全新正品 | 金士顿旗舰店 |
| 3 | 🐟 闲鱼 | ¥720.00 | 几乎全新 | 深圳卖家 |

### 💵 成本分析
- 虾皮成本：¥899.00
- 最低采购价：¥650.00
- ✅ 潜在利润：¥249.00 (27.7%)

---
📋 订单号：S202603181234567
👤 买家：张三
⏰ 时间：2026-03-18 16:45:30
@xiaozhuo
```

---

## ⚙️ 配置说明

### 修改搜索参数

编辑 `config.json`：
```json
{
  "search": {
    "taobao": {
      "enabled": true,           // 是否启用淘宝
      "mall_only": false,        // 仅天猫
      "result_limit": 10         // 结果数量
    },
    "xianyu": {
      "enabled": true,           // 是否启用闲鱼
      "personal_only": true,     // 仅个人闲置
      "exclude_merchants": true  // 排除商家
    }
  }
}
```

### 修改通知设置

编辑 `config.json`：
```json
{
  "notification": {
    "wecom": {
      "enabled": true,
      "mentioned_users": ["xiaozhuo", "chief"]  // 提及的用户
    }
  }
}
```

### 修改检查频率

编辑 `config.json`：
```json
{
  "workflow": {
    "interval_seconds": 300  // 5 分钟
  }
}
```

或修改 Cron：
```bash
crontab -e
# 每 10 分钟
*/10 9-23 * * * /usr/bin/python3 /path/to/workflow.py
```

---

## 🐛 故障排查

### 问题 1: Cron 未执行

**检查 Cron 服务**
```bash
# macOS
sudo launchctl list | grep cron

# Linux
sudo systemctl status cron
```

**查看 Cron 日志**
```bash
tail -f ~/.shopee-monitor/cron.log
```

### 问题 2: 企业微信未收到消息

**测试通知模块**
```bash
python3 wecom_notifier.py --test
```

**检查企业微信插件**
```bash
ls -la ~/.openclaw/extensions/wecom-openclaw-plugin/
```

### 问题 3: 比价结果为空

**检查浏览器登录**
- 访问虾皮/淘宝/闲鱼确认已登录
- 确认 Browser Relay 扩展已启用

**手动测试搜索**
```bash
# 淘宝搜索
open https://www.taobao.com

# 闲鱼搜索
open https://www.goofish.com
```

### 问题 4: 商品解析不准确

**测试解析器**
```bash
python3 product_parser.py "金士顿 DDR5 16G 6000 台式机内存条"
```

**查看输出**
```json
{
  "brand": "金士顿",
  "category": "内存",
  "search_query": "金士顿 16G DDR5 6000 内存"
}
```

---

## 📁 目录结构

```
~/.openclaw/workspace/skills/shopee-monitor/
├── workflow.py              # 主工作流脚本
├── product_parser.py        # 商品名解析
├── shopee_monitor.py        # 虾皮订单监控
├── price_comparator.py      # 价格比较
├── wecom_notifier.py        # 企业微信通知
├── test_workflow.py         # 测试脚本
├── config.json              # 配置文件
├── install-cron.sh          # Cron 安装脚本
├── uninstall-cron.sh        # Cron 卸载脚本
├── README.md                # 详细文档
├── QUICKSTART.md            # 本文档
└── temp/                    # 临时文件
```

---

## 📞 常用命令速查

```bash
# 测试模块
cd ~/.openclaw/workspace/skills/shopee-monitor
python3 test_workflow.py

# 手动执行
python3 workflow.py

# 持续监控
python3 workflow.py --continuous

# 测试通知
python3 wecom_notifier.py --test

# 安装 Cron
bash install-cron.sh

# 卸载 Cron
bash uninstall-cron.sh

# 查看日志
tail -f ~/.shopee-monitor/cron.log

# 查看 Cron
crontab -l | grep 虾皮

# 编辑配置
code ~/.openclaw/workspace/skills/shopee-monitor/config.json
```

---

## ✅ 检查清单

部署前确认：

- [ ] Python 3.8+ 已安装
- [ ] Chrome 浏览器已安装
- [ ] Browser Relay 扩展已启用
- [ ] 虾皮卖家账号已登录
- [ ] 淘宝账号已登录
- [ ] 闲鱼账号已登录
- [ ] 企业微信插件已配置
- [ ] 测试模块通过（test_workflow.py）
- [ ] Cron 已安装（可选）

---

## 📚 更多文档

- **详细文档：** `README.md`
- **完成报告：** `COMPLETION_REPORT.md`
- **工作流设计：** `memory/workflows/shopee-price-comparison.md`
- **开发日志：** `memory/2026-03-18.md`

---

_最后更新：2026-03-18 16:45_
