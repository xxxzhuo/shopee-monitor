#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
虾皮订单监控器 - Shopee Order Monitor

访问虾皮卖家中心，解析待出货订单详情
支持自动登录状态复用（chrome-relay）

用法：
    python3 shopee_monitor.py [--test] [--output json]

配置：
    在 config.json 中设置虾皮卖家中心 URL 和其他参数
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class OrderItem:
    """订单项"""
    name: str  # 商品名称
    spec: str  # 规格
    quantity: int  # 数量
    price: float  # 单价
    shipping: float = 0.0  # 运费


@dataclass
class Order:
    """订单"""
    order_id: str  # 订单号
    buyer: str  # 买家昵称
    items: List[OrderItem]  # 商品列表
    total: float  # 订单总额
    commission: float = 0.0  # 佣金
    status: str = "待出货"  # 订单状态
    timestamp: str = ""  # 下单时间


class ShopeeMonitor:
    """虾皮订单监控器"""
    
    def __init__(self, config_path: str = None):
        self.config = self.load_config(config_path)
        self.orders = []
        self.processed_orders = set()  # 已处理的订单号
        
        # 加载已处理订单记录
        self.load_processed_orders()
    
    def load_config(self, config_path: str = None) -> Dict:
        """加载配置文件"""
        if config_path is None:
            config_path = Path(__file__).parent / "config.json"
        
        default_config = {
            "shopee": {
                "seller_center_url": "https://seller.shopee.com.cn",
                "orders_page": "/portal/sale/order/pending",
                "timeout_ms": 60000
            },
            "browser": {
                "profile": "chrome-relay",
                "target": "host"
            },
            "filters": {
                "status": ["待出货", "等待发货"],
                "exclude_keywords": ["已取消", "已退款"]
            },
            "output": {
                "save_dir": "~/.shopee-monitor/orders",
                "save_format": "json"
            }
        }
        
        try:
            if Path(config_path).exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并配置
                    for key, value in default_config.items():
                        if key not in config:
                            config[key] = value
                        elif isinstance(value, dict):
                            for k, v in value.items():
                                if k not in config[key]:
                                    config[key][k] = v
                    return config
        except Exception as e:
            print(f"⚠️ 加载配置文件失败：{e}，使用默认配置")
        
        return default_config
    
    def load_processed_orders(self):
        """加载已处理订单记录"""
        processed_file = Path(__file__).parent / "processed_orders.json"
        try:
            if processed_file.exists():
                with open(processed_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.processed_orders = set(data.get('order_ids', []))
                    print(f"✅ 已加载 {len(self.processed_orders)} 个已处理订单")
        except Exception as e:
            print(f"⚠️ 加载已处理订单记录失败：{e}")
            self.processed_orders = set()
    
    def save_processed_orders(self):
        """保存已处理订单记录"""
        processed_file = Path(__file__).parent / "processed_orders.json"
        try:
            data = {
                'order_ids': list(self.processed_orders),
                'last_updated': datetime.now().isoformat()
            }
            with open(processed_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"✅ 已保存 {len(self.processed_orders)} 个已处理订单")
        except Exception as e:
            print(f"⚠️ 保存已处理订单记录失败：{e}")
    
    def access_shopee(self) -> bool:
        """访问虾皮卖家中心"""
        print("🌐 正在访问虾皮卖家中心...")
        
        # TODO: 使用浏览器工具访问虾皮
        # 这里需要使用 openclaw 的 browser 工具
        # 由于这是 Python 脚本，实际执行时需要通过 openclaw 调用
        
        url = self.config['shopee']['seller_center_url'] + self.config['shopee']['orders_page']
        print(f"📍 URL: {url}")
        
        # 模拟访问（实际需要用 browser 工具）
        time.sleep(2)
        
        return True
    
    def parse_order_list(self, html_content: str = None) -> List[Dict]:
        """解析订单列表"""
        print("📋 正在解析订单列表...")
        
        # TODO: 解析 HTML 提取订单列表
        # 实际实现需要解析虾皮页面的 DOM 结构
        
        # 模拟返回（测试用）
        orders = []
        
        return orders
    
    def parse_order_detail(self, order_element) -> Optional[Order]:
        """解析订单详情"""
        try:
            # TODO: 从页面元素提取订单信息
            # 需要提取：订单号、买家、商品名、规格、数量、价格、运费等
            
            # 模拟解析（测试用）
            order = Order(
                order_id="S202603181234567",
                buyer="测试买家",
                items=[
                    OrderItem(
                        name="金士顿 DDR5 16G 6000 台式机内存条",
                        spec="16GB DDR5-6000",
                        quantity=2,
                        price=899.00,
                        shipping=10.00
                    )
                ],
                total=1808.00,
                commission=54.24,
                timestamp=datetime.now().isoformat(),
                status="待出货"
            )
            
            return order
            
        except Exception as e:
            print(f"⚠️ 解析订单详情失败：{e}")
            return None
    
    def filter_orders(self, orders: List[Order]) -> List[Order]:
        """过滤订单"""
        filters = self.config.get('filters', {})
        status_filter = filters.get('status', ['待出货'])
        exclude_keywords = filters.get('exclude_keywords', [])
        
        filtered = []
        for order in orders:
            # 过滤状态
            if order.status not in status_filter:
                continue
            
            # 过滤排除关键词
            excluded = False
            for keyword in exclude_keywords:
                if keyword in order.order_id or any(keyword in item.name for item in order.items):
                    excluded = True
                    break
            
            if excluded:
                continue
            
            # 过滤已处理订单
            if order.order_id in self.processed_orders:
                print(f"⏭️  跳过已处理订单：{order.order_id}")
                continue
            
            filtered.append(order)
        
        return filtered
    
    def save_orders(self, orders: List[Order]):
        """保存订单到文件"""
        output_config = self.config.get('output', {})
        save_dir = Path(output_config.get('save_dir', '~/.shopee-monitor/orders')).expanduser()
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # 按日期保存
        date_str = datetime.now().strftime('%Y-%m-%d')
        output_file = save_dir / f"orders_{date_str}.json"
        
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'total_orders': len(orders),
                'orders': [asdict(order) for order in orders]
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 已保存 {len(orders)} 个订单到：{output_file}")
            
        except Exception as e:
            print(f"⚠️ 保存订单失败：{e}")
    
    def monitor(self) -> List[Order]:
        """执行监控流程"""
        print("🦞 虾皮订单监控开始")
        print("=" * 50)
        
        # 1. 访问虾皮卖家中心
        if not self.access_shopee():
            print("❌ 访问虾皮失败")
            return []
        
        # 2. 解析订单列表
        order_elements = self.parse_order_list()
        
        # 3. 解析订单详情
        orders = []
        for element in order_elements:
            order = self.parse_order_detail(element)
            if order:
                orders.append(order)
        
        print(f"📊 共找到 {len(orders)} 个订单")
        
        # 4. 过滤订单
        new_orders = self.filter_orders(orders)
        print(f"✨ 新订单：{len(new_orders)} 个")
        
        # 5. 保存订单
        if new_orders:
            self.save_orders(new_orders)
            
            # 标记为已处理
            for order in new_orders:
                self.processed_orders.add(order.order_id)
            self.save_processed_orders()
        
        print("=" * 50)
        print("🦞 虾皮订单监控完成")
        
        return new_orders
    
    def get_new_orders(self) -> List[Order]:
        """获取新订单（供其他模块调用）"""
        return self.monitor()


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='虾皮订单监控器')
    parser.add_argument('--test', action='store_true', help='测试模式')
    parser.add_argument('--output', choices=['json', 'text'], default='json', help='输出格式')
    parser.add_argument('--config', type=str, help='配置文件路径')
    
    args = parser.parse_args()
    
    monitor = ShopeeMonitor(config_path=args.config)
    
    if args.test:
        print("🧪 测试模式")
        orders = monitor.monitor()
        
        if args.output == 'json':
            print(json.dumps([asdict(o) for o in orders], ensure_ascii=False, indent=2))
        else:
            for order in orders:
                print(f"\n订单号：{order.order_id}")
                print(f"买家：{order.buyer}")
                print(f"商品：{order.items[0].name if order.items else 'N/A'}")
                print(f"总额：¥{order.total:.2f}")
    else:
        orders = monitor.get_new_orders()
        
        if orders:
            print(f"\n✅ 发现 {len(orders)} 个新订单")
            # 这里可以触发后续的比价流程
            # 通过 openclaw 调用 taobao-search 和 xianyu-search 技能
        else:
            print("\n💤 没有新订单")


if __name__ == '__main__':
    main()
