#!/usr/bin/env python3
"""
演示：基于已提取的文本数据进行分析
"""

import json
import re
from dataclasses import dataclass, asdict
from typing import List, Dict
from collections import defaultdict


@dataclass
class PopupRecord:
    position: str
    project: str
    direction: str
    design_summary: str
    stability: str
    ctr: float
    date_range: str
    notes: str
    section: str


@dataclass
class HighCTRPattern:
    feature_type: str
    feature_value: str
    avg_ctr: float
    occurrence_count: int
    confidence: str


# 从文档中提取的原始数据
RAW_DATA = """
HP 1 券 为主 高 49% 24.11.16-24.11-20
HP 2 券 观察效果 高 50% 24.11.16-24.11-20
HP 积分任务组 券 中 47% 25.2.9-25.2.13 SEA ctr 47%
HP 每日抽奖 商品 低 52% 25.03.05-25.03.07
HP 商品组展示 商品 低 19% 25.06.02-25.06.03
HP DailyLazCash 游戏内容 以动效设计为主 低 20% 25.07.17-25.07.18
HP 游戏内容 以动效设计为主 低 25%
HP TapWin 游戏内容 低 21.2% 25.7.30-25.7.31
HP TapWin 游戏内容 低 23% 25.8.3-25.8.4
HP 动效 低 20.7% 25.7.30-25.7.31
HP TapWin 活动素材 情感化场景设计 中高 29.45% 25.11.06-25.11.07
HP TapWin 活动素材 中高 41.52% 25.11.12
HP 每日抽奖活动 游戏元素 标签 中高 33.23% 25.12.6-25.12.8
MA 日常皮肤 券 中 40% 25.04.22-25.04-26 ctr 40%
MA 春日皮肤 券 中 48% 25.04.30-25.05-04 ctr 48%
MA 马戏团皮肤 券 低 54% 25.06.06-25.06.07 SEA ctr 54%
MA 玻璃海皮肤 券 低 38% 25.07.08-25.07.09
MA 每日抽奖 商品展示 中 45% 25.06.04-25.06.05 SEA ctr 45%
MA TapWin 游戏内容 低 21.2% 25.7.30-25.7.31
MA TapWin 游戏内容 低 23% 25.8.3-25.8.4
MA 动效 低 20.7% 25.7.30-25.7.31
MA MergeBoss 权益 无底板设计 低 37.6% 25.09.06-25.09.08
MA MergeBoss 权益 游戏内容 中 39%
MA TapWin 活动素材 中高 46.69% 25.11.11-25.11.13
MA TapWin 活动素材 中高 47.6% 25.11.12
MA 每日抽奖活动 游戏元素 标签 中高 48.27% 25.12.6-25.12.14
DailyLazCash 情感化设计 权益获取倒计时 中高 27.4% 25.12.08-26.01.05 CTR 27.4%
DailyLazCash 权益展示 24% 25.12.15-25.12.18
"""


def parse_raw_data() -> List[PopupRecord]:
    """解析原始数据"""
    records = []
    lines = [l.strip() for l in RAW_DATA.strip().split('\n') if l.strip()]
    
    for line in lines:
        # 提取CTR
        ctr_match = re.search(r'(\d+(?:\.\d+)?)%', line)
        if not ctr_match:
            continue
        ctr = float(ctr_match.group(1))
        
        # 提取位置
        position = '未知'
        for pos in ['HP', 'MA', 'DailyLazCash', 'TapWin', 'MergeBoss']:
            if pos in line:
                position = pos
                break
        
        # 提取稳定性
        stability = '未知'
        if '高' in line:
            stability = '高'
        elif '低' in line:
            stability = '低'
        elif '中' in line:
            stability = '中'
        
        # 提取日期
        date_match = re.search(r'\d{2}\.\d{1,2}\.\d{1,2}[\-\~]\d{2}\.\d{1,2}[\.\-]\d{1,2}', line)
        date_range = date_match.group(0) if date_match else ''
        
        # 提取项目类型
        project_types = ['券', '商品', '游戏内容', '活动素材', '皮肤', '权益', '动效', '情感化设计']
        project = ''
        for pt in project_types:
            if pt in line:
                project = pt
                break
        
        record = PopupRecord(
            position=position,
            project=project,
            direction='',
            design_summary=line,
            stability=stability,
            ctr=ctr,
            date_range=date_range,
            notes='',
            section=''
        )
        records.append(record)
    
    return records


def analyze_patterns(records: List[PopupRecord]) -> List[HighCTRPattern]:
    """分析高点击模式"""
    patterns = []
    
    # 稳定性分析
    stability_groups = defaultdict(list)
    for r in records:
        stability_groups[r.stability].append(r.ctr)
    
    for stability, ctrs in stability_groups.items():
        if ctrs:
            patterns.append(HighCTRPattern(
                feature_type='稳定性',
                feature_value=stability,
                avg_ctr=round(sum(ctrs)/len(ctrs), 2),
                occurrence_count=len(ctrs),
                confidence='high' if len(ctrs) >= 5 else 'medium'
            ))
    
    # 位置分析
    position_groups = defaultdict(list)
    for r in records:
        position_groups[r.position].append(r.ctr)
    
    for position, ctrs in position_groups.items():
        if ctrs:
            patterns.append(HighCTRPattern(
                feature_type='投放位置',
                feature_value=position,
                avg_ctr=round(sum(ctrs)/len(ctrs), 2),
                occurrence_count=len(ctrs),
                confidence='high' if len(ctrs) >= 5 else 'medium'
            ))
    
    # 项目类型分析
    project_groups = defaultdict(list)
    for r in records:
        if r.project:
            project_groups[r.project].append(r.ctr)
    
    for project, ctrs in project_groups.items():
        if ctrs:
            patterns.append(HighCTRPattern(
                feature_type='项目类型',
                feature_value=project,
                avg_ctr=round(sum(ctrs)/len(ctrs), 2),
                occurrence_count=len(ctrs),
                confidence='high' if len(ctrs) >= 3 else 'medium'
            ))
    
    # 按CTR排序
    patterns.sort(key=lambda x: x.avg_ctr, reverse=True)
    return patterns


def generate_recommendations(patterns: List[HighCTRPattern]) -> List[Dict]:
    """生成设计建议"""
    recommendations = []
    
    # 稳定性建议
    stability_patterns = [p for p in patterns if p.feature_type == '稳定性']
    if stability_patterns:
        best = max(stability_patterns, key=lambda x: x.avg_ctr)
        recommendations.append({
            'category': '稳定性策略',
            'recommendation': f"优先采用'{best.feature_value}'稳定性设计，平均CTR达{best.avg_ctr:.1f}%",
            'confidence': best.confidence,
            'data_support': f"基于{best.occurrence_count}个案例"
        })
    
    # 位置建议
    position_patterns = [p for p in patterns if p.feature_type == '投放位置']
    if position_patterns:
        best = max(position_patterns, key=lambda x: x.avg_ctr)
        recommendations.append({
            'category': '投放位置',
            'recommendation': f"'{best.feature_value}'位置表现最佳，平均CTR {best.avg_ctr:.1f}%",
            'confidence': best.confidence,
            'data_support': f"基于{best.occurrence_count}个案例"
        })
    
    # 项目类型建议
    project_patterns = [p for p in patterns if p.feature_type == '项目类型' and p.avg_ctr >= 35]
    for p in project_patterns[:3]:
        recommendations.append({
            'category': '项目类型',
            'recommendation': f"'{p.feature_value}'类型平均CTR {p.avg_ctr:.1f}%，表现优异",
            'confidence': p.confidence,
            'data_support': f"基于{p.occurrence_count}个案例"
        })
    
    return recommendations


def main():
    print("="*70)
    print("🎯 弹窗数据分析提取器 - 演示版")
    print("="*70)
    
    # 解析数据
    records = parse_raw_data()
    print(f"\n📊 成功提取 {len(records)} 条弹窗数据记录\n")
    
    # 统计
    ctrs = [r.ctr for r in records]
    print("📈 CTR统计:")
    print(f"   最高: {max(ctrs)}%")
    print(f"   最低: {min(ctrs)}%")
    print(f"   平均: {sum(ctrs)/len(ctrs):.2f}%")
    print(f"   中位数: {sorted(ctrs)[len(ctrs)//2]:.1f}%")
    print(f"\n   高点击弹窗(≥40%): {len([c for c in ctrs if c >= 40])} 个")
    print(f"   达基准线(≥30%): {len([c for c in ctrs if c >= 30])} 个")
    
    # 分析模式
    patterns = analyze_patterns(records)
    
    print("\n" + "="*70)
    print("🔍 高点击特征模式分析")
    print("="*70)
    
    for p in patterns:
        confidence_icon = "🟢" if p.confidence == 'high' else "🟡"
        print(f"\n{confidence_icon} {p.feature_type}: {p.feature_value}")
        print(f"   平均CTR: {p.avg_ctr:.2f}% | 案例数: {p.occurrence_count} | 置信度: {p.confidence}")
    
    # 生成建议
    recommendations = generate_recommendations(patterns)
    
    print("\n" + "="*70)
    print("💡 基于数据的设计建议")
    print("="*70)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. [{rec['category']}]")
        print(f"   {rec['recommendation']}")
        print(f"   置信度: {rec['confidence']} | {rec['data_support']}")
    
    # 导出JSON
    output = {
        'metadata': {
            'total_records': len(records),
            'analysis_date': '2026-04-14'
        },
        'summary': {
            'ctr_max': max(ctrs),
            'ctr_min': min(ctrs),
            'ctr_avg': round(sum(ctrs)/len(ctrs), 2),
            'high_ctr_count': len([c for c in ctrs if c >= 40]),
            'benchmark_count': len([c for c in ctrs if c >= 30])
        },
        'records': [asdict(r) for r in records],
        'patterns': [asdict(p) for p in patterns],
        'recommendations': recommendations
    }
    
    output_path = '/Users/test/.qoderwork/workspace/mny1e0nhq2m00cw8/popup-generator/data/output/json/analysis_result.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n📁 结果已导出: {output_path}")
    print("="*70)


if __name__ == '__main__':
    main()
