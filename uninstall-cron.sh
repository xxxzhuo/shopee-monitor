#!/bin/bash

# 虾皮比价工作流 - 卸载 Cron 脚本

echo "=============================================="
echo "🦞 虾皮比价工作流 - Cron 卸载脚本"
echo "=============================================="
echo ""

# 备份现有 Cron
echo "📍 备份现有 Cron 配置..."
BACKUP_FILE="$HOME/crontab_backup_before_remove_$(date +%Y%m%d_%H%M%S).txt"
crontab -l > "$BACKUP_FILE" 2>/dev/null || echo "" > "$BACKUP_FILE"
echo "✅ 已备份到：$BACKUP_FILE"

# 移除虾皮相关 Cron
echo ""
echo "📍 移除虾皮比价工作流 Cron 任务..."

TEMP_CRON=$(mktemp)
crontab -l 2>/dev/null | grep -v "虾皮" | grep -v "shopee-monitor" > "$TEMP_CRON"
crontab "$TEMP_CRON"
EXIT_CODE=$?
rm -f "$TEMP_CRON"

if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ Cron 任务已移除"
else
    echo "⚠️  移除失败，请手动编辑：crontab -e"
fi

# 验证
echo ""
echo "📍 验证剩余 Cron 任务:"
echo "----------------------------------------"
crontab -l 2>/dev/null || echo "无 Cron 任务"
echo "----------------------------------------"

echo ""
echo "✅ 卸载完成！"
echo ""
echo "如需重新安装，运行："
echo "  cd ~/.openclaw/workspace/skills/shopee-monitor"
echo "  bash install-cron.sh"
