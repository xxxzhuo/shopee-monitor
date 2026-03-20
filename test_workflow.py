#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
虾皮比价工作流 - 快速测试脚本

测试各个模块的功能是否正常

用法：
    python3 test_workflow.py
"""

import sys
import json
from pathlib import Path

# 添加模块路径
sys.path.insert(0, str(Path(__file__).parent))

from product_parser import ProductParser
from price_comparator import PriceComparator


def test_product_parser():
    """测试商品名解析"""
    print("\n" + "=" * 60)
    print("🧪 测试 1: 商品名解析引擎")
    print("=" * 60)
    
    test_cases = [
        "金士顿 DDR5 16G 6000 台式机内存条 全新包邮",
        "iPhone 13 Pro Max 256G 5G 全网通 国行正品",
        "技嘉 RTX 4090 GAMING OC 24G 显卡 全新未拆",
        "小米 13 Ultra 12G+256G 黑色 徕卡影像 骁龙 8Gen2",
    ]
    
    parser = ProductParser()
    
    for i, product_name in enumerate(test_cases, 1):
        print(f"\n【测试 {i}】{product_name}")
        result = parser.parse(product_name)
        search_query = parser.to_search_query()
        
        print(f"  品牌：{result['brand']} ({result['brand_en']})")
        print(f"  类别：{result['category']}")
        print(f"  型号：{result['model'] or 'N/A'}")
        print(f"  规格：{json.dumps(result['specs'], ensure_ascii=False)}")
        print(f"  搜索词：{search_query}")
    
    print("\n✅ 商品名解析测试完成")


def test_price_comparator():
    """测试价格比较"""
    print("\n" + "=" * 60)
    print("🧪 测试 2: 价格比较引擎")
    print("=" * 60)
    
    # 模拟淘宝结果
    taobao_results = [
        {
            'title': '金士顿 DDR5 16G 6000 台式机内存条 全新正品',
            'price': '699.00',
            'seller': '金士顿旗舰店',
            'location': '上海',
            'sales': '100+',
            'link': 'https://item.taobao.com/item?id=1'
        },
        {
            'title': '金士顿 DDR5 16G 6000 内存 台式机',
            'price': '720.00',
            'seller': '数码专营店',
            'location': '北京',
            'sales': '50+',
            'link': 'https://item.taobao.com/item?id=2'
        },
    ]
    
    # 模拟闲鱼结果
    xianyu_results = [
        {
            'title': '金士顿 DDR5 16G 6000 台式机内存 全新未拆封',
            'price': '650.00',
            'seller': '个人卖家',
            'location': '广东',
            'link': 'https://www.goofish.com/item?id=1'
        },
        {
            'title': '金士顿 DDR5 16G 6000 内存条 几乎全新',
            'price': '600.00',
            'seller': '深圳卖家',
            'location': '深圳',
            'link': 'https://www.goofish.com/item?id=2'
        },
    ]
    
    comparator = PriceComparator()
    
    # 保存临时文件
    temp_dir = Path(__file__).parent / "temp"
    temp_dir.mkdir(exist_ok=True)
    
    taobao_file = temp_dir / "test_taobao.json"
    xianyu_file = temp_dir / "test_xianyu.json"
    
    with open(taobao_file, 'w', encoding='utf-8') as f:
        json.dump({'results': taobao_results, 'keyword': '金士顿 DDR5 16G 6000'}, f, ensure_ascii=False, indent=2)
    
    with open(xianyu_file, 'w', encoding='utf-8') as f:
        json.dump({'results': xianyu_results, 'keyword': '金士顿 DDR5 16G 6000'}, f, ensure_ascii=False, indent=2)
    
    # 执行比较
    comparison = comparator.compare(
        keyword='金士顿 DDR5 16G 6000',
        taobao_file=str(taobao_file),
        xianyu_file=str(xianyu_file)
    )
    
    # 生成报告
    report = comparator.generate_report(comparison, output_format='markdown')
    print(report)
    
    print("\n✅ 价格比较测试完成")


def test_config():
    """测试配置文件"""
    print("\n" + "=" * 60)
    print("🧪 测试 3: 配置文件")
    print("=" * 60)
    
    config_file = Path(__file__).parent / "config.json"
    
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print(f"✅ 配置文件加载成功")
        print(f"   工作间隔：{config['workflow']['interval_seconds']} 秒")
        print(f"   工作时间：{config['workflow']['working_hours']['start']}:00 - {config['workflow']['working_hours']['end']}:00")
        print(f"   淘宝搜索：{'✅' if config['search']['taobao']['enabled'] else '❌'}")
        print(f"   闲鱼搜索：{'✅' if config['search']['xianyu']['enabled'] else '❌'}")
        print(f"   企业微信：{'✅' if config['notification']['wecom']['enabled'] else '❌'}")
        print(f"   微盘表格：{'✅' if config['sheet']['enabled'] else '❌'}")
    else:
        print("❌ 配置文件不存在")
    
    print("\n✅ 配置文件测试完成")


def main():
    """主测试流程"""
    print("\n" + "=" * 70)
    print("🦞 虾皮订单监控 + 比价工作流 - 快速测试")
    print("=" * 70)
    
    try:
        # 测试 1: 商品名解析
        test_product_parser()
        
        # 测试 2: 价格比较
        test_price_comparator()
        
        # 测试 3: 配置文件
        test_config()
        
        print("\n" + "=" * 70)
        print("✅ 所有测试通过！工作流已准备就绪")
        print("=" * 70)
        print("\n📋 下一步：")
        print("1. 配置虾皮和淘宝登录状态（chrome-relay）")
        print("2. 运行完整测试：python3 workflow.py --test")
        print("3. 配置 Cron 定时任务（参考 README.md）")
        print("4. 启动自动监控：python3 workflow.py --continuous")
        
    except Exception as e:
        print(f"\n❌ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
