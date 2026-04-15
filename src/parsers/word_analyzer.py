#!/usr/bin/env python3
"""
Word弹窗数据分析提取器
从Word文档中提取CTR数据、设计特征和核心洞察
"""

import re
import json
import zipfile
from xml.etree import ElementTree as ET
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import os


@dataclass
class PopupRecord:
    """单个弹窗数据记录"""
    position: str           # 位置: HP/MA/DailyLazCash/TapWin等
    project: str            # 项目名称
    direction: str          # 设计方向
    design_summary: str     # 设计方案描述
    stability: str          # 稳定性: 高/中/低
    ctr: float             # CTR点击率
    date_range: str        # 上线时间
    notes: str             # 备注/分析
    section: str           # 所属章节


@dataclass
class DesignInsight:
    """设计洞察"""
    category: str          # 分类
    insight: str           # 洞察内容
    recommendation: str    # 建议
    priority: str          # 优先级


@dataclass
class HighCTRPattern:
    """高点击特征模式"""
    feature_type: str      # 特征类型: color/position/layout/copy
    feature_value: str     # 特征值
    avg_ctr: float        # 平均CTR
    occurrence_count: int  # 出现次数
    confidence: str        # 置信度: high/medium/low


class PopupWordAnalyzer:
    """Word弹窗数据分析器"""
    
    # 命名空间
    NAMESPACES = {
        'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
        'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
    }
    
    def __init__(self, docx_path: str):
        self.docx_path = docx_path
        self.raw_text = []
        self.tables = []
        self.records: List[PopupRecord] = []
        self.insights: List[DesignInsight] = []
        
    def extract_text(self) -> List[str]:
        """从docx提取所有文本段落"""
        with zipfile.ZipFile(self.docx_path, 'r') as z:
            xml_content = z.read('word/document.xml')
        
        root = ET.fromstring(xml_content)
        paragraphs = []
        
        for para in root.findall('.//w:p', self.NAMESPACES):
            texts = []
            for t in para.findall('.//w:t', self.NAMESPACES):
                if t.text:
                    texts.append(t.text)
            if texts:
                paragraphs.append(''.join(texts))
        
        self.raw_text = [p.strip() for p in paragraphs if p.strip()]
        return self.raw_text
    
    def extract_tables(self) -> List[List[List[str]]]:
        """提取所有表格数据"""
        with zipfile.ZipFile(self.docx_path, 'r') as z:
            xml_content = z.read('word/document.xml')
        
        root = ET.fromstring(xml_content)
        tables = []
        
        for table in root.findall('.//w:tbl', self.NAMESPACES):
            table_data = []
            for row in table.findall('.//w:tr', self.NAMESPACES):
                row_data = []
                for cell in row.findall('.//w:tc', self.NAMESPACES):
                    cell_texts = []
                    for t in cell.findall('.//w:t', self.NAMESPACES):
                        if t.text:
                            cell_texts.append(t.text)
                    row_data.append(''.join(cell_texts).strip())
                table_data.append(row_data)
            tables.append(table_data)
        
        self.tables = tables
        return tables
    
    def parse_ctr_value(self, text: str) -> Optional[float]:
        """从文本中提取CTR百分比值"""
        # 匹配各种CTR格式: 49%, CTR 47%, SEA ctr 54%等
        patterns = [
            r'(?:CTR|ctr)\s*(\d+(?:\.\d+)?)\s*%',
            r'(\d+(?:\.\d+)?)\s*%',
            r'(\d+(?:\.\d+)?)%'
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return float(match.group(1))
        return None
    
    def parse_date_range(self, text: str) -> Optional[str]:
        """提取日期范围"""
        # 匹配格式: 24.11.16-24.11-20, 25.2.9-25.2.13等
        pattern = r'\d{2}\.\d{1,2}\.\d{1,2}[\-\~]\d{2}\.\d{1,2}[\.\-]\d{1,2}'
        match = re.search(pattern, text)
        if match:
            return match.group(0)
        return None
    
    def determine_stability(self, text: str) -> str:
        """判断稳定性等级"""
        text_lower = text.lower()
        if '高' in text or 'high' in text_lower:
            return '高'
        elif '低' in text or 'low' in text_lower:
            return '低'
        elif '中' in text or 'medium' in text_lower:
            return '中'
        return '未知'
    
    def extract_position(self, text: str) -> str:
        """提取位置信息"""
        positions = ['HP', 'MA', 'DailyLazCash', 'TapWin', 'MergeBoss', 'OPGUIDE', 'POPGUIDE']
        for pos in positions:
            if pos in text:
                return pos
        return '未知'
    
    def analyze_tables(self):
        """分析表格数据，提取结构化记录"""
        current_section = ""
        
        for table_idx, table in enumerate(self.tables):
            if not table:
                continue
            
            # 识别表格类型
            header_row = table[0] if table else []
            header_text = ' '.join(header_row).lower()
            
            # 判断是否是数据表格
            is_data_table = any(keyword in header_text for keyword in 
                              ['位置', '项目', 'ctr', '稳定性', '设计方案'])
            
            if is_data_table:
                # 解析表头映射
                col_map = {}
                for idx, col in enumerate(header_row):
                    col_lower = col.lower()
                    if '位置' in col:
                        col_map['position'] = idx
                    elif '项目' in col:
                        col_map['project'] = idx
                    elif '方向' in col:
                        col_map['direction'] = idx
                    elif '设计' in col and '方案' in col:
                        col_map['design'] = idx
                    elif '稳定性' in col:
                        col_map['stability'] = idx
                    elif '图片' in col or 'ctr' in col_lower:
                        col_map['ctr'] = idx
                    elif '时间' in col:
                        col_map['date'] = idx
                    elif '备注' in col:
                        col_map['notes'] = idx
                
                # 解析数据行
                for row in table[1:]:
                    if len(row) < 3:
                        continue
                    
                    # 提取CTR
                    ctr_value = None
                    for cell in row:
                        ctr = self.parse_ctr_value(cell)
                        if ctr:
                            ctr_value = ctr
                            break
                    
                    # 只记录有CTR数据的行
                    if ctr_value:
                        record = PopupRecord(
                            position=row[col_map.get('position', 0)] if 'position' in col_map else self.extract_position(' '.join(row)),
                            project=row[col_map.get('project', 1)] if 'project' in col_map else '',
                            direction=row[col_map.get('direction', 2)] if 'direction' in col_map else '',
                            design_summary=row[col_map.get('design', 3)] if 'design' in col_map else '',
                            stability=self.determine_stability(' '.join(row)),
                            ctr=ctr_value,
                            date_range=self.parse_date_range(' '.join(row)) or '',
                            notes=row[col_map.get('notes', -1)] if 'notes' in col_map and col_map['notes'] < len(row) else '',
                            section=current_section
                        )
                        self.records.append(record)
    
    def extract_insights(self):
        """从文本中提取设计洞察"""
        insight_keywords = [
            '核心洞察', '结论', '建议', '策略', '优先级',
            '验证', '表明', '说明', '发现'
        ]
        
        for i, text in enumerate(self.raw_text):
            # 查找洞察关键词
            for keyword in insight_keywords:
                if keyword in text:
                    # 获取上下文
                    context_start = max(0, i - 1)
                    context_end = min(len(self.raw_text), i + 3)
                    context = ' '.join(self.raw_text[context_start:context_end])
                    
                    # 确定分类
                    category = self._classify_insight(context)
                    
                    insight = DesignInsight(
                        category=category,
                        insight=text,
                        recommendation=self._extract_recommendation(context),
                        priority=self._determine_priority(context)
                    )
                    self.insights.append(insight)
                    break
    
    def _classify_insight(self, context: str) -> str:
        """分类洞察类型"""
        if any(k in context for k in ['颜色', '色调', '背景色']):
            return '颜色设计'
        elif any(k in context for k in ['布局', '排版', '展示']):
            return '布局设计'
        elif any(k in context for k in ['游戏', '玩法', '元素']):
            return '游戏化设计'
        elif any(k in context for k in ['权益', '奖励', '券']):
            return '权益展示'
        elif any(k in context for k in ['动效', '动画']):
            return '动效设计'
        elif any(k in context for k in ['主题', '皮肤', '氛围']):
            return '主题设计'
        else:
            return '综合策略'
    
    def _extract_recommendation(self, context: str) -> str:
        """提取建议内容"""
        # 查找建议类语句
        rec_patterns = [
            r'建议([^。]+)',
            r'应([^。]+)',
            r'需要([^。]+)',
            r'避免([^。]+)',
            r'尽量([^。]+)'
        ]
        for pattern in rec_patterns:
            match = re.search(pattern, context)
            if match:
                return match.group(0)
        return ''
    
    def _determine_priority(self, context: str) -> str:
        """确定优先级"""
        if any(k in context for k in ['核心', '关键', '必须', '优先']):
            return '高'
        elif any(k in context for k in ['建议', '可以', '考虑']):
            return '中'
        return '低'
    
    def analyze_high_ctr_patterns(self) -> List[HighCTRPattern]:
        """分析高点击特征模式"""
        patterns = []
        
        # 按CTR排序记录
        sorted_records = sorted(self.records, key=lambda x: x.ctr, reverse=True)
        high_ctr_records = [r for r in sorted_records if r.ctr >= 40]  # CTR >= 40%视为高点击
        
        # 分析稳定性与CTR关系
        stability_ctr = defaultdict(list)
        for r in self.records:
            stability_ctr[r.stability].append(r.ctr)
        
        for stability, ctrs in stability_ctr.items():
            if ctrs:
                patterns.append(HighCTRPattern(
                    feature_type='stability',
                    feature_value=stability,
                    avg_ctr=sum(ctrs) / len(ctrs),
                    occurrence_count=len(ctrs),
                    confidence='high' if len(ctrs) >= 3 else 'medium'
                ))
        
        # 分析位置与CTR关系
        position_ctr = defaultdict(list)
        for r in self.records:
            position_ctr[r.position].append(r.ctr)
        
        for position, ctrs in position_ctr.items():
            if ctrs:
                patterns.append(HighCTRPattern(
                    feature_type='position',
                    feature_value=position,
                    avg_ctr=sum(ctrs) / len(ctrs),
                    occurrence_count=len(ctrs),
                    confidence='high' if len(ctrs) >= 3 else 'medium'
                ))
        
        # 从设计描述中提取关键词模式
        design_keywords = [
            ('平台化', 'platform'),
            ('游戏化', 'game'),
            ('浅色背景', 'light_bg'),
            ('动效', 'animation'),
            ('权益', 'benefit'),
            ('场景化', 'scenario'),
            ('情感化', 'emotional'),
            ('标签', 'tag'),
            ('商品', 'product'),
            ('券', 'coupon')
        ]
        
        for keyword, key in design_keywords:
            matching_records = [r for r in self.records if keyword in r.design_summary]
            if matching_records:
                avg_ctr = sum(r.ctr for r in matching_records) / len(matching_records)
                patterns.append(HighCTRPattern(
                    feature_type='design_element',
                    feature_value=keyword,
                    avg_ctr=avg_ctr,
                    occurrence_count=len(matching_records),
                    confidence='high' if len(matching_records) >= 3 else 'medium'
                ))
        
        # 按CTR排序
        patterns.sort(key=lambda x: x.avg_ctr, reverse=True)
        return patterns
    
    def generate_summary(self) -> Dict:
        """生成分析摘要"""
        if not self.records:
            return {}
        
        ctrs = [r.ctr for r in self.records]
        
        return {
            'total_records': len(self.records),
            'ctr_statistics': {
                'min': min(ctrs),
                'max': max(ctrs),
                'avg': round(sum(ctrs) / len(ctrs), 2),
                'median': round(sorted(ctrs)[len(ctrs)//2], 2)
            },
            'high_ctr_count': len([c for c in ctrs if c >= 40]),
            'benchmark_achievement': len([c for c in ctrs if c >= 30]),  # 基准30%
            'position_distribution': self._count_by_field('position'),
            'stability_distribution': self._count_by_field('stability')
        }
    
    def _count_by_field(self, field: str) -> Dict:
        """按字段统计分布"""
        counts = defaultdict(int)
        for r in self.records:
            value = getattr(r, field, '未知')
            counts[value] += 1
        return dict(counts)
    
    def analyze(self):
        """执行完整分析"""
        print("📄 正在提取文本...")
        self.extract_text()
        
        print("📊 正在提取表格...")
        self.extract_tables()
        
        print("🔍 正在分析表格数据...")
        self.analyze_tables()
        
        print("💡 正在提取设计洞察...")
        self.extract_insights()
        
        print(f"✅ 分析完成！共提取 {len(self.records)} 条记录")
        
    def export_json(self, output_path: str):
        """导出分析结果为JSON"""
        result = {
            'metadata': {
                'source_file': os.path.basename(self.docx_path),
                'total_records': len(self.records),
                'analysis_date': self._get_current_date()
            },
            'summary': self.generate_summary(),
            'records': [asdict(r) for r in self.records],
            'insights': [asdict(i) for i in self.insights],
            'high_ctr_patterns': [asdict(p) for p in self.analyze_high_ctr_patterns()],
            'recommendations': self._generate_recommendations()
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"📁 结果已导出: {output_path}")
        return result
    
    def _get_current_date(self) -> str:
        """获取当前日期"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d')
    
    def _generate_recommendations(self) -> List[Dict]:
        """基于数据生成设计建议"""
        recommendations = []
        
        # 获取高点击模式
        patterns = self.analyze_high_ctr_patterns()
        
        # 稳定性建议
        stability_patterns = [p for p in patterns if p.feature_type == 'stability']
        if stability_patterns:
            best_stability = max(stability_patterns, key=lambda x: x.avg_ctr)
            recommendations.append({
                'category': '稳定性策略',
                'recommendation': f"优先采用'{best_stability.feature_value}'稳定性设计，平均CTR达{best_stability.avg_ctr:.1f}%",
                'confidence': best_stability.confidence,
                'data_support': f"基于{best_stability.occurrence_count}个案例"
            })
        
        # 设计元素建议
        element_patterns = [p for p in patterns if p.feature_type == 'design_element' and p.avg_ctr >= 40]
        for p in element_patterns[:3]:  # 前3个高点击元素
            recommendations.append({
                'category': '设计元素',
                'recommendation': f"使用'{p.feature_value}'元素，平均CTR {p.avg_ctr:.1f}%",
                'confidence': p.confidence,
                'data_support': f"基于{p.occurrence_count}个案例"
            })
        
        # 位置建议
        position_patterns = [p for p in patterns if p.feature_type == 'position']
        if position_patterns:
            best_position = max(position_patterns, key=lambda x: x.avg_ctr)
            recommendations.append({
                'category': '投放位置',
                'recommendation': f"'{best_position.feature_value}'位置表现最佳，平均CTR {best_position.avg_ctr:.1f}%",
                'confidence': best_position.confidence,
                'data_support': f"基于{best_position.occurrence_count}个案例"
            })
        
        return recommendations
    
    def print_summary(self):
        """打印分析摘要"""
        summary = self.generate_summary()
        
        print("\n" + "="*60)
        print("📊 弹窗数据分析摘要")
        print("="*60)
        print(f"总记录数: {summary.get('total_records', 0)}")
        print(f"\nCTR统计:")
        print(f"  最高: {summary.get('ctr_statistics', {}).get('max', 0)}%")
        print(f"  平均: {summary.get('ctr_statistics', {}).get('avg', 0)}%")
        print(f"  中位数: {summary.get('ctr_statistics', {}).get('median', 0)}%")
        print(f"\n高点击弹窗(≥40%): {summary.get('high_ctr_count', 0)} 个")
        print(f"达基准线(≥30%): {summary.get('benchmark_achievement', 0)} 个")
        
        print("\n位置分布:")
        for pos, count in summary.get('position_distribution', {}).items():
            print(f"  {pos}: {count} 个")
        
        print("\n稳定性分布:")
        for stab, count in summary.get('stability_distribution', {}).items():
            print(f"  {stab}: {count} 个")
        
        print("\n" + "="*60)


def main():
    """主函数"""
    import sys
    
    # 默认路径
    default_input = "/Users/test/Downloads/弹窗资源位分析.docx"
    default_output = "/Users/test/.qoderwork/workspace/mny1e0nhq2m00cw8/popup-generator/data/output/json/analysis_result.json"
    
    # 获取路径参数
    input_path = sys.argv[1] if len(sys.argv) > 1 else default_input
    output_path = sys.argv[2] if len(sys.argv) > 2 else default_output
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 执行分析
    print(f"🔍 分析文件: {input_path}")
    analyzer = PopupWordAnalyzer(input_path)
    analyzer.analyze()
    analyzer.print_summary()
    
    # 导出结果
    result = analyzer.export_json(output_path)
    
    # 打印建议
    print("\n💡 基于数据的设计建议:")
    print("-"*60)
    for i, rec in enumerate(result['recommendations'], 1):
        print(f"{i}. [{rec['category']}] {rec['recommendation']}")
        print(f"   置信度: {rec['confidence']}, {rec['data_support']}")
        print()
    
    return result


if __name__ == '__main__':
    main()
