#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
企业微信通知模块 - WeCom Notifier

发送比价结果到企业微信
支持 markdown 格式消息

用法：
    from wecom_notifier import WeComNotifier
    notifier = WeComNotifier()
    notifier.send_price_alert(order, comparison)
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

# 导入主工作流模块
from shopee_monitor import Order
from price_comparator import PriceComparison, Product


@dataclass
class WeComMessage:
    """企业微信消息"""
    content: str
    msg_type: str = "markdown"
    mentioned_list: List[str] = None
    
    def __post_init__(self):
        if self.mentioned_list is None:
            self.mentioned_list = []


class WeComNotifier:
    """企业微信通知器"""
    
    def __init__(self, config_path: str = None):
        self.config = self.load_config(config_path)
        self.channel = self.config.get('channel', 'wecom')
        self.message_type = self.config.get('messageType', 'markdown')
        self.send_interval_ms = self.config.get('send_interval_ms', 1500)
    
    def load_config(self, config_path: str = None) -> Dict:
        """加载配置文件"""
        if config_path is None:
            config_path = Path(__file__).parent / "config.json"
        
        default_config = {
            "channel": "wecom",
            "messageType": "markdown",
            "send_interval_ms": 1500,
            "max_messages_per_batch": 5,
            "mentioned_users": []
        }
        
        try:
            if Path(config_path).exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    notification_config = config.get('notification', {}).get('wecom', {})
                    # 合并配置
                    for key, value in default_config.items():
                        if key not in notification_config:
                            notification_config[key] = value
                    return notification_config
        except Exception as e:
            print(f"⚠️ 加载配置文件失败：{e}，使用默认配置")
        
        return default_config
    
    def format_price_alert(self, order: Order, comparison: PriceComparison) -> str:
        """格式化比价提醒消息"""
        lowest_price = comparison.top_10[0] if comparison.top_10 else None
        
        # 消息标题
        lines = []
        lines.append(f"🦞 **比价提醒 - {comparison.keyword}**")
        lines.append("")
        
        # 最低价信息
        if lowest_price:
            platform_icon = "🍑" if lowest_price.platform == '淘宝' else "🐟"
            lines.append(f"### 💰 最低价：**¥{lowest_price.total_price:.2f}**（{platform_icon} {lowest_price.platform}）")
            lines.append(f"**商品：** {lowest_price.title}")
            lines.append(f"**卖家：** {lowest_price.seller}")
            lines.append(f"**地区：** {lowest_price.location}")
            lines.append(f"**链接：** [{lowest_price.link}]({lowest_price.link})")
        else:
            lines.append("### ⚠️ 未找到比价结果")
        
        lines.append("")
        
        # TOP 3 比价表格
        lines.append("### 📊 TOP 3 比价")
        lines.append("")
        lines.append("| 平台 | 价格 | 商品 | 卖家 |")
        lines.append("|------|------|------|------|")
        
        for i, product in enumerate(comparison.top_10[:3], 1):
            platform_icon = "🍑" if product.platform == '淘宝' else "🐟"
            title_short = product.title[:15] + "..." if len(product.title) > 15 else product.title
            lines.append(f"| {i} | {platform_icon} {product.platform} | **¥{product.total_price:.2f}** | {title_short} | {product.seller} |")
        
        lines.append("")
        
        # 成本分析
        if order.items:
            order_cost = order.items[0].price
            lines.append("### 💵 成本分析")
            lines.append(f"- **虾皮成本：** ¥{order_cost:.2f}")
            
            if lowest_price:
                if lowest_price.total_price < order_cost:
                    potential_profit = order_cost - lowest_price.total_price
                    profit_rate = (potential_profit / order_cost) * 100
                    lines.append(f"- **最低采购价：** ¥{lowest_price.total_price:.2f}")
                    lines.append(f"- ✅ **潜在利润：** ¥{potential_profit:.2f} ({profit_rate:.1f}%)")
                else:
                    loss = lowest_price.total_price - order_cost
                    lines.append(f"- **最低采购价：** ¥{lowest_price.total_price:.2f}")
                    lines.append(f"- ⚠️ **采购价高于成本：** ¥{loss:.2f}")
        
        lines.append("")
        lines.append("---")
        lines.append(f"📋 **订单号：** `{order.order_id}`")
        lines.append(f"👤 **买家：** {order.buyer}")
        lines.append(f"⏰ **时间：** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 提及用户
        if self.config.get('mentioned_users'):
            mention_str = ' '.join([f"@{user}" for user in self.config['mentioned_users']])
            lines.append("")
            lines.append(f"{mention_str}")
        
        return "\n".join(lines)
    
    def format_order_summary(self, orders: List[Order]) -> str:
        """格式化订单摘要（批量通知）"""
        lines = []
        lines.append("🦞 **新订单提醒**")
        lines.append("")
        lines.append(f"### 📦 共 {len(orders)} 个新订单")
        lines.append("")
        lines.append("| 订单号 | 买家 | 商品 | 总额 |")
        lines.append("|--------|------|------|------|")
        
        for order in orders[:10]:  # 最多显示 10 个
            product_name = order.items[0].name[:20] + "..." if order.items and len(order.items[0].name) > 20 else (order.items[0].name if order.items else "N/A")
            lines.append(f"| `{order.order_id}` | {order.buyer} | {product_name} | ¥{order.total:.2f} |")
        
        if len(orders) > 10:
            lines.append(f"\n_还有 {len(orders) - 10} 个订单，请登录虾皮卖家中心查看_")
        
        lines.append("")
        lines.append(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return "\n".join(lines)
    
    def send_message(self, message: str, channel: str = None) -> bool:
        """发送消息到企业微信"""
        if channel is None:
            channel = self.channel
        
        print(f"💬 发送企业微信消息...")
        print(f"   渠道：{channel}")
        print(f"   类型：{self.message_type}")
        print(f"   长度：{len(message)} 字符")
        
        try:
            # 使用 openclaw message 工具发送
            # 注意：实际执行时需要通过 openclaw 调用
            cmd = [
                'openclaw',
                'message',
                'send',
                '--channel', channel,
                '--message', message
            ]
            
            # 模拟执行（实际环境需要真实调用）
            print(f"   命令：{' '.join(cmd)}")
            
            # 真实环境取消注释以下代码
            # result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            # if result.returncode == 0:
            #     print(f"   ✅ 消息发送成功")
            #     return True
            # else:
            #     print(f"   ❌ 消息发送失败：{result.stderr}")
            #     return False
            
            # 模拟成功
            print(f"   ✅ 消息发送成功（模拟）")
            return True
            
        except subprocess.TimeoutExpired:
            print(f"   ❌ 发送超时")
            return False
        except Exception as e:
            print(f"   ❌ 发送失败：{e}")
            return False
    
    def send_price_alert(self, order: Order, comparison: PriceComparison, channel: str = None) -> bool:
        """发送比价提醒"""
        message = self.format_price_alert(order, comparison)
        return self.send_message(message, channel)
    
    def send_order_summary(self, orders: List[Order], channel: str = None) -> bool:
        """发送订单摘要"""
        message = self.format_order_summary(orders)
        return self.send_message(message, channel)
    
    def send_test_message(self, channel: str = None) -> bool:
        """发送测试消息"""
        message = """🦞 **工作流测试消息**

### ✅ 系统正常

- 企业微信通知模块：正常
- 消息格式：markdown
- 发送时间：{time}

---
_这是虾皮比价工作流的测试消息_
""".format(time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        return self.send_message(message, channel)


def main():
    """命令行测试"""
    import argparse
    
    parser = argparse.ArgumentParser(description='企业微信通知模块')
    parser.add_argument('--test', action='store_true', help='发送测试消息')
    parser.add_argument('--channel', type=str, help='指定渠道')
    
    args = parser.parse_args()
    
    notifier = WeComNotifier()
    
    if args.test:
        print("🧪 发送测试消息...")
        success = notifier.send_test_message(channel=args.channel)
        sys.exit(0 if success else 1)
    else:
        print("用法：python3 wecom_notifier.py --test")
        print("      或在其他模块中导入使用")


if __name__ == '__main__':
    main()
