#!/bin/bash

# 虾皮比价工作流 - Cron 安装脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 配置
WORKFLOW_DIR="$HOME/.openclaw/workspace/skills/shopee-monitor"
LOG_DIR="$HOME/.shopee-monitor"
PYTHON_PATH="/usr/bin/python3"
CRON_SCHEDULE="*/5 9-23 * * *"

echo "=============================================="
echo "🦞 虾皮比价工作流 - Cron 安装脚本"
echo "=============================================="
echo ""

# 1. 检查 Python
echo "📍 检查 Python 环境..."
if command -v python3 &> /dev/null; then
    PYTHON_PATH=$(which python3)
    echo -e "${GREEN}✅ Python 已安装：$PYTHON_PATH${NC}"
else
    echo -e "${RED}❌ Python3 未安装${NC}"
    echo "请先安装 Python 3.8+"
    exit 1
fi

# 2. 检查脚本文件
echo ""
echo "📍 检查工作流脚本..."
if [ -f "$WORKFLOW_DIR/workflow.py" ]; then
    echo -e "${GREEN}✅ 工作流脚本存在${NC}"
else
    echo -e "${RED}❌ 工作流脚本不存在：$WORKFLOW_DIR/workflow.py${NC}"
    exit 1
fi

# 3. 创建日志目录
echo ""
echo "📍 创建日志目录..."
if [ ! -d "$LOG_DIR" ]; then
    mkdir -p "$LOG_DIR"
    echo -e "${GREEN}✅ 日志目录已创建：$LOG_DIR${NC}"
else
    echo -e "${YELLOW}⚠️  日志目录已存在${NC}"
fi

# 4. 测试脚本执行
echo ""
echo "📍 测试脚本执行..."
cd "$WORKFLOW_DIR"
if python3 test_workflow.py > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 测试通过${NC}"
else
    echo -e "${YELLOW}⚠️  测试失败，继续安装...${NC}"
fi

# 5. 检查 Cron 服务
echo ""
echo "📍 检查 Cron 服务..."
if command -v crontab &> /dev/null; then
    echo -e "${GREEN}✅ Cron 可用${NC}"
else
    echo -e "${RED}❌ Cron 未安装${NC}"
    echo "请安装 Cron 服务"
    exit 1
fi

# 6. 备份现有 Cron
echo ""
echo "📍 备份现有 Cron 配置..."
BACKUP_FILE="$HOME/crontab_backup_$(date +%Y%m%d_%H%M%S).txt"
crontab -l > "$BACKUP_FILE" 2>/dev/null || echo "" > "$BACKUP_FILE"
echo -e "${GREEN}✅ 已备份到：$BACKUP_FILE${NC}"

# 7. 添加 Cron 任务
echo ""
echo "📍 添加 Cron 任务..."

# 创建临时文件
TEMP_CRON=$(mktemp)

# 复制现有 Cron
crontab -l > "$TEMP_CRON" 2>/dev/null || true

# 添加注释
echo "" >> "$TEMP_CRON"
echo "# 虾皮订单监控 + 比价工作流 - 每 5 分钟执行（9:00-23:00）" >> "$TEMP_CRON"
echo "# 安装时间：$(date '+%Y-%m-%d %H:%M:%S')" >> "$TEMP_CRON"

# 添加 Cron 任务
CRON_JOB="$CRON_SCHEDULE $PYTHON_PATH $WORKFLOW_DIR/workflow.py >> $LOG_DIR/cron.log 2>&1"
echo "$CRON_JOB" >> "$TEMP_CRON"

# 安装 Cron
crontab "$TEMP_CRON"
CRON_EXIT_CODE=$?

# 清理临时文件
rm -f "$TEMP_CRON"

if [ $CRON_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✅ Cron 任务已添加${NC}"
    echo ""
    echo "📋 Cron 配置详情:"
    echo "   频率：每 5 分钟"
    echo "   时间：09:00 - 23:00"
    echo "   命令：$PYTHON_PATH $WORKFLOW_DIR/workflow.py"
    echo "   日志：$LOG_DIR/cron.log"
else
    echo -e "${RED}❌ Cron 任务添加失败${NC}"
    exit 1
fi

# 8. 验证 Cron
echo ""
echo "📍 验证 Cron 配置..."
echo ""
echo "当前 Cron 任务列表:"
echo "----------------------------------------"
crontab -l | grep -A 2 "虾皮"
echo "----------------------------------------"

# 9. 启动说明
echo ""
echo -e "${GREEN}=============================================="
echo "✅ 安装完成！"
echo "==============================================${NC}"
echo ""
echo "📋 下一步操作:"
echo ""
echo "1. 查看 Cron 日志（等待 5 分钟后）:"
echo "   tail -f $LOG_DIR/cron.log"
echo ""
echo "2. 手动测试工作流:"
echo "   cd $WORKFLOW_DIR"
echo "   python3 workflow.py --test"
echo ""
echo "3. 查看已安装的 Cron:"
echo "   crontab -l"
echo ""
echo "4. 如需卸载 Cron:"
echo "   crontab -e"
echo "   # 删除包含 '虾皮' 的行"
echo ""
echo "5. 确保浏览器登录状态:"
echo "   - 访问 https://seller.shopee.com.cn 并登录"
echo "   - 访问 https://www.taobao.com 并登录"
echo "   - 确保 Chrome Browser Relay 扩展已启用"
echo ""
echo "⏰ 第一次执行将在下一个 5 分钟间隔（如 14:35, 14:40 等）"
echo ""
