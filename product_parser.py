#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
商品名解析引擎 - Product Name Parser

从电商平台商品名中提取品牌、型号、规格等关键信息
支持虾皮、淘宝、闲鱼等平台商品名解析

用法：
    python3 product_parser.py "商品名称"

示例：
    python3 product_parser.py "金士顿 DDR5 16G 6000 台式机内存条"
    python3 product_parser.py "iPhone 13 Pro Max 256G 5G 全网通"
"""

import re
import sys
import json
from typing import Dict, List, Optional, Tuple


class ProductParser:
    """商品名解析器"""
    
    # 品牌词典（持续扩展）
    BRANDS = {
        # 存储/内存
        '金士顿': ['Kingston', '金士顿'],
        '三星': ['Samsung', '三星'],
        '海力士': ['SK Hynix', '海力士', 'Hynix'],
        '镁光': ['Micron', '镁光', 'Crucial'],
        '南亚': ['Nanya', '南亚'],
        '威刚': ['ADATA', '威刚'],
        '芝奇': ['G.SKILL', '芝奇'],
        '海盗船': ['Corsair', '海盗船'],
        
        # 显卡
        '华硕': ['ASUS', '华硕'],
        '微星': ['MSI', '微星'],
        '技嘉': ['GIGABYTE', '技嘉'],
        '影驰': ['GALAXY', '影驰'],
        '七彩虹': ['Colorful', '七彩虹'],
        '索泰': ['ZOTAC', '索泰'],
        
        # 手机
        '苹果': ['Apple', '苹果', 'iPhone'],
        '华为': ['Huawei', '华为'],
        '小米': ['Xiaomi', '小米', 'Redmi'],
        'OPPO': ['OPPO', '欧珀'],
        'VIVO': ['VIVO', '维沃'],
        '荣耀': ['Honor', '荣耀'],
        
        # 电脑
        '联想': ['Lenovo', '联想'],
        '戴尔': ['Dell', '戴尔'],
        '惠普': ['HP', '惠普'],
        '宏碁': ['Acer', '宏碁'],
    }
    
    # 规格关键词
    SPEC_PATTERNS = {
        '内存容量': r'(\d+[GMK])B?',  # 8G, 16G, 512GB
        '内存代数': r'(DDR[2-5]|LPDDR[2-5])',  # DDR4, DDR5, LPDDR4
        '内存频率': r'(\d{3,4})\s*MHz',  # 3200MHz, 6000
        '硬盘容量': r'(\d+[GT])B',  # 256GB, 1TB, 2TB
        '屏幕尺寸': r'(\d{1,2}\.?\d*)\s*[寸英寸]',  # 6.7 寸，15.6 英寸
        '颜色': r'(黑色 | 白色 | 银色 | 灰色 | 蓝色 | 红色 | 粉色 | 金色)',
    }
    
    # 排除词（广告/无关信息）
    EXCLUDE_WORDS = [
        '现货', '包邮', '全新', '二手', '正品', '行货',
        '国行', '港版', '美版', '日版', '韩版',
        '拆机', '库存', '清仓', '特价', '促销',
        '包邮', '顺丰', '快递', '当天发', '次日达',
        '吃鸡', '游戏', '办公', '学生', '商务',
        '爆款', '热卖', '推荐', '必备', '神器',
    ]
    
    def __init__(self):
        self.result = {
            'brand': None,
            'brand_en': None,
            'model': None,
            'specs': {},
            'category': None,
            'cleaned_name': None,
            'original_name': None,
        }
    
    def detect_brand(self, text: str) -> Optional[str]:
        """检测品牌"""
        text_upper = text.upper()
        
        for brand_cn, brand_variants in self.BRANDS.items():
            for variant in brand_variants:
                if variant.upper() in text_upper or variant in text:
                    self.result['brand'] = brand_cn
                    self.result['brand_en'] = brand_variants[0]  # 英文名
                    return brand_cn
        
        return None
    
    def extract_specs(self, text: str) -> Dict[str, str]:
        """提取规格参数"""
        specs = {}
        
        for spec_name, pattern in self.SPEC_PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                specs[spec_name] = matches[0]
        
        # 特殊处理：RTX 3080, RTX 4090 等型号
        gpu_match = re.search(r'(RTX|GTX|RX)\s*(\d{4})', text, re.IGNORECASE)
        if gpu_match:
            specs['显卡型号'] = f"{gpu_match.group(1)} {gpu_match.group(2)}"
        
        # 特殊处理：iPhone 13 Pro Max 等型号
        phone_match = re.search(r'(iPhone|iPad)\s*(\d+\s*(Pro\s*Max|Pro|Plus|Mini)?)', text, re.IGNORECASE)
        if phone_match:
            specs['手机型号'] = f"{phone_match.group(1)} {phone_match.group(2)}".strip()
        
        self.result['specs'] = specs
        return specs
    
    def extract_model(self, text: str) -> Optional[str]:
        """提取型号"""
        # 尝试从规格中组合型号
        specs = self.result['specs']
        
        if '显卡型号' in specs:
            self.result['model'] = specs['显卡型号']
            return specs['显卡型号']
        
        if '手机型号' in specs:
            self.result['model'] = specs['手机型号']
            return specs['手机型号']
        
        # 尝试提取其他型号模式
        model_patterns = [
            r'([A-Z]{2,4}-\d{4,})',  # XX-1234
            r'([A-Z]\d{3,})',  # X123
            r'(\w+\s+\w+\s+\d+)',  # Word Word 123
        ]
        
        for pattern in model_patterns:
            match = re.search(pattern, text)
            if match:
                self.result['model'] = match.group(1)
                return match.group(1)
        
        return None
    
    def detect_category(self, text: str) -> Optional[str]:
        """检测商品类别"""
        category_keywords = {
            '内存': ['内存', 'RAM', 'DDR', 'LPDDR'],
            '硬盘': ['硬盘', 'SSD', 'HDD', '固态', '机械硬盘'],
            '显卡': ['显卡', 'GPU', 'RTX', 'GTX', 'RX', '独显'],
            '手机': ['手机', 'iPhone', 'iPad', '平板'],
            '笔记本': ['笔记本', ' laptop', '轻薄本', '游戏本'],
            '台式机': ['台式机', '主机', 'desktop'],
            '主板': ['主板', 'motherboard', 'B550', 'Z690'],
            'CPU': ['CPU', '处理器', 'Ryzen', 'Core', 'i5', 'i7', 'i9'],
        }
        
        text_upper = text.upper()
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword.upper() in text_upper:
                    self.result['category'] = category
                    return category
        
        return None
    
    def clean_name(self, text: str) -> str:
        """清理商品名（移除广告词）"""
        cleaned = text
        
        # 移除排除词
        for word in self.EXCLUDE_WORDS:
            cleaned = cleaned.replace(word, '')
        
        # 移除多余空格
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        # 移除特殊符号
        cleaned = re.sub(r'[【】\[\]〖〗◆★●○]', '', cleaned)
        
        self.result['cleaned_name'] = cleaned
        return cleaned
    
    def parse(self, product_name: str) -> Dict:
        """完整解析流程"""
        self.result['original_name'] = product_name
        
        # 1. 清理商品名
        self.clean_name(product_name)
        
        # 2. 检测品牌
        self.detect_brand(self.result['cleaned_name'])
        
        # 3. 检测类别
        self.detect_category(self.result['cleaned_name'])
        
        # 4. 提取规格
        self.extract_specs(self.result['cleaned_name'])
        
        # 5. 提取型号
        self.extract_model(self.result['cleaned_name'])
        
        return self.result
    
    def to_search_query(self) -> str:
        """生成搜索关键词"""
        parts = []
        
        if self.result['brand']:
            parts.append(self.result['brand'])
        
        if self.result['model']:
            parts.append(self.result['model'])
        
        # 添加关键规格
        specs = self.result['specs']
        if '内存容量' in specs:
            parts.append(f"{specs['内存容量']}")
        if '内存代数' in specs:
            parts.append(f"{specs['内存代数']}")
        if '内存频率' in specs:
            parts.append(f"{specs['内存频率']}")
        if '显卡型号' in specs:
            parts.append(f"{specs['显卡型号']}")
        
        if self.result['category']:
            parts.append(self.result['category'])
        
        return ' '.join(parts)


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法：python3 product_parser.py \"商品名称\"")
        print("示例：python3 product_parser.py \"金士顿 DDR5 16G 6000 台式机内存条\"")
        sys.exit(1)
    
    product_name = ' '.join(sys.argv[1:])
    
    parser = ProductParser()
    result = parser.parse(product_name)
    search_query = parser.to_search_query()
    
    # 输出 JSON 格式
    output = {
        'original': result['original_name'],
        'cleaned': result['cleaned_name'],
        'brand': result['brand'],
        'brand_en': result['brand_en'],
        'model': result['model'],
        'category': result['category'],
        'specs': result['specs'],
        'search_query': search_query,
    }
    
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
