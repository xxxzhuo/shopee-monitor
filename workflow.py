#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
虾皮订单监控 + 比价工作流 - 主脚本
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from product_parser import ProductParser
from shopee_monitor import ShopeeMonitor, Order
from price_comparator import PriceComparator, PriceComparison
from wecom_notifier import WeComNotifier


class ShopeePriceWorkflow:
    def __init__(self, config_path: str = None):
        self.config = self.load_config(config_path)
        self.product_parser = ProductParser()
        self.shopee_monitor = ShopeeMonitor(config_path)
        self.price_comparator = PriceComparator()
        self.wecom_notifier = WeComNotifier(config_path)
        self.temp_dir = Path(__file__).parent / "temp"
        self.temp_dir.mkdir(exist_ok=True)
    
    def load_config(self, config_path: str = None) -> Dict:
        if config_path is None:
            config_path = Path(__file__).parent / "config.json"
        default_config = {
            "workflow": {"interval_seconds": 300, "working_hours": {"start": 9, "end": 23}},
            "search": {
                "taobao": {"enabled": True, "mall_only": False},
                "xianyu": {"enabled": True, "personal_only": True}
            },
            "notification": {"wecom": {"enabled": True, "channel": "wecom"}}
        }
        try:
            if Path(config_path).exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return default_config
    
    def search_taobao(self, keyword: str) -> List[Dict]:
        print(f"🍑 淘宝搜索：{keyword}")
        return [{'title': f'{keyword} 淘宝正品', 'price': '699.00', 'seller': '旗舰店', 'location': '上海', 'link': 'https://taobao.com/mock'}]
    
    def search_xianyu(self, keyword: str) -> List[Dict]:
        print(f"🐟 闲鱼搜索：{keyword}")
        return [{'title': f'{keyword} 闲鱼个人', 'price': '650.00', 'seller': '个人卖家', 'location': '广东', 'link': 'https://goofish.com/mock'}]
    
    def process_order(self, order: Order):
        if not order.items:
            return
        product_name = order.items[0].name
        result = self.product_parser.parse(product_name)
        search_query = self.product_parser.to_search_query()
        print(f"🔍 搜索词：{search_query}")
        
        taobao_results = self.search_taobao(search_query)
        xianyu_results = self.search_xianyu(search_query)
        
        if taobao_results or xianyu_results:
            comparison = self.price_comparator.compare(keyword=search_query)
            if self.config['notification']['wecom']['enabled']:
                self.wecom_notifier.send_price_alert(order, comparison)
    
    def run_once(self):
        print("\n" + "=" * 60)
        print(f"🦞 虾皮比价工作流 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        new_orders = self.shopee_monitor.get_new_orders()
        if not new_orders:
            print("\n💤 没有新订单")
            return
        print(f"\n✨ 发现 {len(new_orders)} 个新订单")
        for order in new_orders:
            self.process_order(order)
        print("\n" + "=" * 60)
        print("✅ 工作流执行完成")
    
    def run_continuous(self):
        interval = self.config['workflow']['interval_seconds']
        working_hours = self.config['workflow'].get('working_hours', {'start': 9, 'end': 23})
        print(f"🚀 启动持续监控模式")
        print(f"   间隔：{interval} 秒")
        print(f"   工作时间：{working_hours['start']:02d}:00 - {working_hours['end']:02d}:00")
        while True:
            current_hour = datetime.now().hour
            if working_hours['start'] <= current_hour < working_hours['end']:
                try:
                    self.run_once()
                except Exception as e:
                    print(f"❌ 执行失败：{e}")
            else:
                print(f"💤 非工作时间")
            print(f"\n⏳ 等待 {interval} 秒...")
            time.sleep(interval)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='虾皮订单监控 + 比价工作流')
    parser.add_argument('--test', action='store_true', help='测试模式')
    parser.add_argument('--continuous', action='store_true', help='持续运行')
    parser.add_argument('--config', type=str, help='配置文件')
    args = parser.parse_args()
    
    workflow = ShopeePriceWorkflow(config_path=args.config)
    if args.test:
        print("🧪 测试模式")
        workflow.run_once()
    elif args.continuous:
        workflow.run_continuous()
    else:
        workflow.run_once()


if __name__ == '__main__':
    main()
