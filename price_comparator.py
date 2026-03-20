#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
价格比较引擎 - Price Comparator

合并淘宝 + 闲鱼搜索结果，去重排序，生成比价报告

用法：
    python3 price_comparator.py --taobao taobao.json --xianyu xianyu.json
"""

import json
import argparse
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class Product:
    """商品"""
    platform: str  # 平台（淘宝/闲鱼）
    price: float  # 价格
    title: str  # 商品标题
    seller: str  # 卖家
    location: str = ""  # 地区
    sales: str = ""  # 销量
    link: str = ""  # 链接
    shipping: float = 0.0  # 运费
    total_price: float = 0.0  # 到手价
    
    def __post_init__(self):
        if self.total_price == 0.0:
            self.total_price = self.price + self.shipping


@dataclass
class PriceComparison:
    """比价结果"""
    keyword: str  # 搜索关键词
    total_results: int  # 总结果数
    top_10: List[Product]  # TOP 10
    price_range: Dict[str, float]  # 价格区间
    platform_stats: Dict[str, Dict]  # 平台统计


class PriceComparator:
    """价格比较器"""
    
    def __init__(self):
        self.taobao_results = []
        self.xianyu_results = []
        self.merged_results = []
    
    def load_taobao_results(self, filepath: str):
        """加载淘宝结果"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.taobao_results = data.get('results', [])
                print(f"✅ 加载淘宝结果：{len(self.taobao_results)} 条")
        except Exception as e:
            print(f"⚠️ 加载淘宝结果失败：{e}")
            self.taobao_results = []
    
    def load_xianyu_results(self, filepath: str):
        """加载闲鱼结果"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.xianyu_results = data.get('results', [])
                print(f"✅ 加载闲鱼结果：{len(self.xianyu_results)} 条")
        except Exception as e:
            print(f"⚠️ 加载闲鱼结果失败：{e}")
            self.xianyu_results = []
    
    def parse_price(self, price_str: str) -> float:
        """解析价格字符串"""
        if not price_str:
            return 0.0
        
        try:
            # 移除货币符号
            price_str = price_str.replace('¥', '').replace('元', '').replace('￥', '').strip()
            
            # 处理"万"单位
            if '万' in price_str:
                price_str = price_str.replace('万', '')
                return float(price_str) * 10000
            
            # 处理"千"单位
            if '千' in price_str:
                price_str = price_str.replace('千', '')
                return float(price_str) * 1000
            
            return float(price_str)
        except:
            return 0.0
    
    def normalize_product(self, item: Dict, platform: str) -> Product:
        """标准化商品数据"""
        price = self.parse_price(item.get('price', '0'))
        shipping = self.parse_price(item.get('shipping', '0'))
        
        return Product(
            platform=platform,
            price=price,
            title=item.get('title', ''),
            seller=item.get('seller', item.get('shop', '')),
            location=item.get('location', ''),
            sales=item.get('sales', ''),
            link=item.get('link', item.get('url', '')),
            shipping=shipping,
            total_price=price + shipping
        )
    
    def merge_results(self, keyword: str = ""):
        """合并结果"""
        print("🔀 正在合并结果...")
        
        # 标准化淘宝结果
        for item in self.taobao_results:
            product = self.normalize_product(item, '淘宝')
            if product.price > 0:  # 只保留有效价格
                self.merged_results.append(product)
        
        # 标准化闲鱼结果
        for item in self.xianyu_results:
            product = self.normalize_product(item, '闲鱼')
            if product.price > 0:  # 只保留有效价格
                self.merged_results.append(product)
        
        print(f"📊 合并后总数：{len(self.merged_results)} 条")
    
    def deduplicate(self):
        """去重"""
        print("🔄 正在去重...")
        
        seen_links = set()
        unique_results = []
        
        for product in self.merged_results:
            # 基于链接去重
            link_key = product.link.split('?')[0] if product.link else product.title[:50]
            
            if link_key not in seen_links:
                seen_links.add(link_key)
                unique_results.append(product)
        
        self.merged_results = unique_results
        print(f"✨ 去重后数量：{len(self.merged_results)} 条")
    
    def sort_by_price(self):
        """价格升序排序"""
        print("📈 正在排序...")
        self.merged_results.sort(key=lambda p: p.total_price)
    
    def get_top_n(self, n: int = 10) -> List[Product]:
        """获取 TOP N"""
        return self.merged_results[:n]
    
    def calculate_stats(self) -> Dict:
        """计算统计信息"""
        if not self.merged_results:
            return {}
        
        prices = [p.total_price for p in self.merged_results]
        
        # 平台统计
        taobao_items = [p for p in self.merged_results if p.platform == '淘宝']
        xianyu_items = [p for p in self.merged_results if p.platform == '闲鱼']
        
        stats = {
            'price_range': {
                'min': min(prices),
                'max': max(prices),
                'avg': sum(prices) / len(prices)
            },
            'platform_stats': {
                '淘宝': {
                    'count': len(taobao_items),
                    'min_price': min([p.total_price for p in taobao_items]) if taobao_items else 0,
                    'avg_price': sum([p.total_price for p in taobao_items]) / len(taobao_items) if taobao_items else 0
                },
                '闲鱼': {
                    'count': len(xianyu_items),
                    'min_price': min([p.total_price for p in xianyu_items]) if xianyu_items else 0,
                    'avg_price': sum([p.total_price for p in xianyu_items]) / len(xianyu_items) if xianyu_items else 0
                }
            }
        }
        
        return stats
    
    def compare(self, keyword: str = "", taobao_file: str = None, xianyu_file: str = None) -> PriceComparison:
        """完整比价流程"""
        print("🦞 价格比较开始")
        print("=" * 50)
        
        # 1. 加载结果
        if taobao_file:
            self.load_taobao_results(taobao_file)
        if xianyu_file:
            self.load_xianyu_results(xianyu_file)
        
        # 2. 合并结果
        self.merge_results(keyword)
        
        # 3. 去重
        self.deduplicate()
        
        # 4. 排序
        self.sort_by_price()
        
        # 5. 获取 TOP 10
        top_10 = self.get_top_n(10)
        
        # 6. 计算统计
        stats = self.calculate_stats()
        
        # 7. 生成报告
        comparison = PriceComparison(
            keyword=keyword,
            total_results=len(self.merged_results),
            top_10=top_10,
            price_range=stats.get('price_range', {}),
            platform_stats=stats.get('platform_stats', {})
        )
        
        print("=" * 50)
        print("🦞 价格比较完成")
        
        return comparison
    
    def generate_report(self, comparison: PriceComparison, output_format: str = 'markdown') -> str:
        """生成比价报告"""
        if output_format == 'json':
            return json.dumps(asdict(comparison), ensure_ascii=False, indent=2)
        
        # Markdown 格式
        lines = []
        lines.append(f"🦞 比价报告 - {comparison.keyword}")
        lines.append("")
        lines.append(f"### 📊 总览")
        lines.append(f"- 总结果数：{comparison.total_results} 条")
        lines.append(f"- 价格区间：¥{comparison.price_range.get('min', 0):.2f} - ¥{comparison.price_range.get('max', 0):.2f}")
        lines.append(f"- 平均价格：¥{comparison.price_range.get('avg', 0):.2f}")
        lines.append("")
        
        # 平台统计
        lines.append(f"### 🏪 平台分布")
        for platform, stats in comparison.platform_stats.items():
            lines.append(f"- **{platform}**: {stats['count']} 个，最低价 ¥{stats['min_price']:.2f}，均价 ¥{stats['avg_price']:.2f}")
        lines.append("")
        
        # TOP 10 列表
        lines.append(f"### 📦 TOP 10 商品（价格升序）")
        lines.append("")
        lines.append("| # | 平台 | 价格 | 商品标题 | 卖家 | 地区 | 链接 |")
        lines.append("|---|------|------|----------|------|------|------|")
        
        for i, product in enumerate(comparison.top_10, 1):
            platform_icon = "🍑" if product.platform == '淘宝' else "🐟"
            title_short = product.title[:30] + "..." if len(product.title) > 30 else product.title
            lines.append(f"| {i} | {platform_icon} {product.platform} | **¥{product.total_price:.2f}** | {title_short} | {product.seller} | {product.location} | [🔗]({product.link}) |")
        
        lines.append("")
        lines.append("---")
        lines.append(f"_生成时间：{__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_")
        
        return "\n".join(lines)


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(description='价格比较引擎')
    parser.add_argument('--taobao', type=str, help='淘宝结果文件路径')
    parser.add_argument('--xianyu', type=str, help='闲鱼结果文件路径')
    parser.add_argument('--keyword', type=str, default='', help='搜索关键词')
    parser.add_argument('--output', choices=['json', 'markdown'], default='markdown', help='输出格式')
    parser.add_argument('--save', type=str, help='保存结果到文件')
    
    args = parser.parse_args()
    
    comparator = PriceComparator()
    comparison = comparator.compare(
        keyword=args.keyword,
        taobao_file=args.taobao,
        xianyu_file=args.xianyu
    )
    
    # 生成报告
    report = comparator.generate_report(comparison, output_format=args.output)
    
    # 输出或保存
    if args.save:
        with open(args.save, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"✅ 报告已保存到：{args.save}")
    else:
        print(report)


if __name__ == '__main__':
    main()
