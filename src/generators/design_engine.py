#!/usr/bin/env python3
"""
智能设计生成引擎
基于历史高点击数据自动生成弹窗设计方案
"""

import json
import random
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class PopupDesign:
    """弹窗设计方案"""
    design_id: str
    theme: str
    amount: str
    currency: str
    position: str
    layout_type: str
    colors: Dict[str, str]
    typography: Dict[str, Dict]
    copy: Dict[str, str]
    visual_elements: List[str]
    stability_level: str
    expected_ctr: float
    size: Dict[str, int]
    languages: List[str]


class DesignEngine:
    """设计引擎"""
    
    def __init__(self, config_path: str = "config/design_rules.json"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.rules = json.load(f)
    
    def generate_design(
        self,
        theme: str,
        amount: str,
        currency: str = "₫",
        position: str = "MA",
        languages: List[str] = None,
        size_preset: str = "mobile_full"
    ) -> PopupDesign:
        """
        生成弹窗设计方案
        
        Args:
            theme: 主题 (如: "新用户奖励", "限时优惠")
            amount: 金额 (如: "100K", "50%")
            currency: 货币符号
            position: 投放位置 (HP/MA)
            languages: 语言列表
            size_preset: 尺寸预设
        """
        if languages is None:
            languages = ["zh", "en", "id", "th", "vi"]
        
        # 生成设计ID
        design_id = f"POP{datetime.now().strftime('%y%m%d')}{random.randint(1000, 9999)}"
        
        # 选择布局类型 (基于高点击模式)
        layout_type = self._select_layout_type(position)
        
        # 选择配色方案
        colors = self._select_color_scheme(theme)
        
        # 生成文案
        copy = self._generate_copy(theme, amount, currency, languages)
        
        # 选择视觉元素
        visual_elements = self._select_visual_elements(theme, layout_type)
        
        # 确定稳定性等级
        stability_level = self._determine_stability_level(theme)
        
        # 预测CTR
        expected_ctr = self._predict_ctr(position, layout_type, stability_level)
        
        # 获取尺寸
        size = self.rules["size_presets"][size_preset]
        
        # 构建字体配置
        typography = self._build_typography(languages)
        
        return PopupDesign(
            design_id=design_id,
            theme=theme,
            amount=amount,
            currency=currency,
            position=position,
            layout_type=layout_type,
            colors=colors,
            typography=typography,
            copy=copy,
            visual_elements=visual_elements,
            stability_level=stability_level,
            expected_ctr=expected_ctr,
            size=size,
            languages=languages
        )
    
    def _select_layout_type(self, position: str) -> str:
        """基于位置选择布局类型"""
        layouts = self.rules["layout_rules"]["high_ctr_layouts"]
        
        # HP位置更适合短期爆发型设计
        if position == "HP":
            weights = [0.4, 0.6]  # 更偏向大额权益型
        else:
            weights = [0.6, 0.4]  # MA更偏向中心聚焦型
        
        selected = random.choices(layouts, weights=weights)[0]
        return selected["name"]
    
    def _select_color_scheme(self, theme: str) -> Dict[str, str]:
        """选择配色方案"""
        high_ctr_colors = self.rules["color_strategy"]["high_ctr_colors"]
        
        # 根据主题选择主色
        theme_color_map = {
            "奖励": "#FF6B35",
            "优惠": "#FF9500",
            "金币": "#FFD60A",
            "红包": "#FF375F",
            "限时": "#FF375F",
            "新用户": "#FF6B35"
        }
        
        # 匹配主题关键词
        primary_color = None
        for keyword, color in theme_color_map.items():
            if keyword in theme:
                primary_color = color
                break
        
        # 默认使用最高CTR颜色
        if not primary_color:
            primary_color = high_ctr_colors[0]["color"]
        
        # 构建完整配色
        return {
            "primary": primary_color,
            "secondary": "#FF9500",
            "background": "#FFFFFF",
            "background_alt": "#FFF9E6",
            "text_primary": "#1A1A1A",
            "text_secondary": "#666666",
            "text_white": "#FFFFFF",
            "accent": "#FFD60A"
        }
    
    def _generate_copy(
        self,
        theme: str,
        amount: str,
        currency: str,
        languages: List[str]
    ) -> Dict[str, Dict[str, str]]:
        """生成多语言文案"""
        
        # 中文文案模板
        zh_templates = {
            "新用户奖励": {
                "title": f"新用户专享",
                "subtitle": f"{amount} {currency} 奖励等你来拿",
                "cta": "立即领取",
                "badge": "限时"
            },
            "限时优惠": {
                "title": f"限时特惠",
                "subtitle": f"最高可领 {amount} {currency}",
                "cta": "马上参与",
                "badge": "即将结束"
            },
            "签到奖励": {
                "title": f"签到领奖励",
                "subtitle": f"连续签到领 {amount} {currency}",
                "cta": "立即签到",
                "badge": "今日"
            },
            "邀请好友": {
                "title": f"邀请有奖",
                "subtitle": f"每邀1人得 {amount} {currency}",
                "cta": "立即分享",
                "badge": "专属"
            }
        }
        
        # 获取中文文案
        zh_copy = zh_templates.get(theme, {
            "title": f"{theme}",
            "subtitle": f"领取 {amount} {currency} 奖励",
            "cta": "立即领取",
            "badge": "限时"
        })
        
        # 构建多语言文案
        copy = {"zh": zh_copy}
        
        # 简单翻译映射 (实际项目中应使用翻译API)
        translations = {
            "en": {
                "新用户奖励": "New User Reward",
                "限时优惠": "Limited Offer",
                "签到奖励": "Check-in Reward",
                "邀请好友": "Invite Friends",
                "立即领取": "Claim Now",
                "马上参与": "Join Now",
                "立即签到": "Check In",
                "立即分享": "Share Now",
                "限时": "Limited",
                "即将结束": "Ending Soon",
                "今日": "Today",
                "专属": "Exclusive",
                "奖励等你来拿": f"Get {amount} {currency} reward",
                "最高可领": f"Get up to {amount} {currency}",
                "连续签到领": f"Check in for {amount} {currency}",
                "每邀1人得": f"Get {amount} {currency} per invite"
            },
            "id": {
                "新用户奖励": "Hadiah Pengguna Baru",
                "限时优惠": "Penawaran Terbatas",
                "立即领取": "Klaim Sekarang",
                "限时": "Terbatas"
            },
            "th": {
                "新用户奖励": "รางวัลผู้ใช้ใหม่",
                "限时优惠": "ข้อเสนอจำกัดเวลา",
                "立即领取": "รับเลย",
                "限时": "จำกัดเวลา"
            },
            "vi": {
                "新用户奖励": "Thưởng Ngườii Dùng Mới",
                "限时优惠": "Ưu Đãi Có Hạn",
                "立即领取": "Nhận Ngay",
                "限时": "Có Hạn"
            }
        }
        
        for lang in languages:
            if lang == "zh":
                continue
            
            trans = translations.get(lang, translations["en"])
            copy[lang] = {
                "title": trans.get(zh_copy["title"], zh_copy["title"]),
                "subtitle": trans.get(zh_copy["subtitle"], zh_copy["subtitle"]),
                "cta": trans.get(zh_copy["cta"], zh_copy["cta"]),
                "badge": trans.get(zh_copy["badge"], zh_copy["badge"])
            }
        
        return copy
    
    def _select_visual_elements(self, theme: str, layout_type: str) -> List[str]:
        """选择视觉元素"""
        elements = []
        
        # 基础元素
        elements.extend([
            "rounded_card_background",
            "soft_shadow",
            "gradient_overlay"
        ])
        
        # 根据布局添加元素
        if layout_type == "大额权益型":
            elements.extend([
                "amount_glow_effect",
                "currency_icon",
                "sparkle_decoration"
            ])
        
        # 根据主题添加元素
        if "金币" in theme or "奖励" in theme:
            elements.extend([
                "coin_animation_hint",
                "golden_particles"
            ])
        elif "限时" in theme:
            elements.extend([
                "countdown_badge",
                "urgency_indicator"
            ])
        
        return elements
    
    def _determine_stability_level(self, theme: str) -> str:
        """确定稳定性等级"""
        # 长期运营主题使用高稳定性
        long_term_themes = ["签到", "日常", "基础"]
        # 短期活动使用低稳定性
        short_term_themes = ["限时", "大促", "节日"]
        
        for t in long_term_themes:
            if t in theme:
                return "high"
        
        for t in short_term_themes:
            if t in theme:
                return "low"
        
        return "medium"
    
    def _predict_ctr(self, position: str, layout_type: str, stability: str) -> float:
        """预测CTR"""
        base_ctr = self.rules["position_strategy"][position]["avg_ctr"]
        
        # 布局加成
        layout_bonus = 0
        for layout in self.rules["layout_rules"]["high_ctr_layouts"]:
            if layout["name"] == layout_type:
                layout_bonus = layout["ctr"] - 35  # 相对于基准的提升
                break
        
        # 稳定性加成
        stability_bonus = {
            "high": 5,
            "medium": 0,
            "low": -3
        }.get(stability, 0)
        
        predicted = base_ctr + layout_bonus * 0.3 + stability_bonus
        return round(min(predicted, 55), 1)  # 上限55%
    
    def _build_typography(self, languages: List[str]) -> Dict:
        """构建字体配置"""
        typography = {}
        
        for lang in languages:
            lang_config = self.rules["languages"].get(lang, self.rules["languages"]["en"])
            
            base_sizes = self.rules["typography"]
            
            # 泰语需要放大字号
            size_multiplier = 1.1 if lang == "th" else 1.0
            
            typography[lang] = {
                "title": {
                    "font_family": lang_config["font"],
                    "font_size": int(base_sizes["title"]["font_size"].replace("px", "")) * size_multiplier,
                    "font_weight": base_sizes["title"]["font_weight"],
                    "color": base_sizes["title"]["color"]
                },
                "subtitle": {
                    "font_family": lang_config["font"],
                    "font_size": int(base_sizes["subtitle"]["font_size"].replace("px", "")) * size_multiplier,
                    "font_weight": base_sizes["subtitle"]["font_weight"],
                    "color": base_sizes["subtitle"]["color"]
                },
                "amount": {
                    "font_family": lang_config["font"],
                    "font_size": int(base_sizes["amount"]["font_size"].replace("px", "")) * size_multiplier,
                    "font_weight": base_sizes["amount"]["font_weight"],
                    "color": base_sizes["amount"]["color"]
                },
                "cta": {
                    "font_family": lang_config["font"],
                    "font_size": int(base_sizes["cta_button"]["font_size"].replace("px", "")) * size_multiplier,
                    "font_weight": base_sizes["cta_button"]["font_weight"],
                    "color": base_sizes["cta_button"]["color"]
                }
            }
        
        return typography
    
    def export_design_spec(self, design: PopupDesign, output_path: str):
        """导出设计规范JSON"""
        spec = {
            "design_id": design.design_id,
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "version": "1.0",
                "theme": design.theme,
                "expected_ctr": design.expected_ctr
            },
            "canvas": {
                "width": design.size["width"],
                "height": design.size["height"],
                "background_color": design.colors["background"]
            },
            "layers": [
                {
                    "name": "background",
                    "type": "rectangle",
                    "fill": design.colors["background"],
                    "x": 0,
                    "y": 0,
                    "width": design.size["width"],
                    "height": design.size["height"]
                },
                {
                    "name": "card_background",
                    "type": "rounded_rectangle",
                    "fill": design.colors["background"],
                    "x": 40,
                    "y": 200,
                    "width": design.size["width"] - 80,
                    "height": design.size["height"] - 400,
                    "corner_radius": 24
                },
                {
                    "name": "title_text",
                    "type": "text",
                    "content": design.copy["zh"]["title"],
                    "x": design.size["width"] / 2,
                    "y": 350,
                    "font_family": design.typography["zh"]["title"]["font_family"],
                    "font_size": design.typography["zh"]["title"]["font_size"],
                    "color": design.colors["text_primary"],
                    "alignment": "center"
                },
                {
                    "name": "amount_display",
                    "type": "text",
                    "content": f"{design.amount} {design.currency}",
                    "x": design.size["width"] / 2,
                    "y": 500,
                    "font_family": design.typography["zh"]["amount"]["font_family"],
                    "font_size": design.typography["zh"]["amount"]["font_size"],
                    "color": design.colors["primary"],
                    "alignment": "center",
                    "effects": ["glow"] if "amount_glow_effect" in design.visual_elements else []
                },
                {
                    "name": "cta_button",
                    "type": "rounded_rectangle",
                    "fill": design.colors["primary"],
                    "x": 80,
                    "y": design.size["height"] - 300,
                    "width": design.size["width"] - 160,
                    "height": 100,
                    "corner_radius": 50
                },
                {
                    "name": "cta_text",
                    "type": "text",
                    "content": design.copy["zh"]["cta"],
                    "x": design.size["width"] / 2,
                    "y": design.size["height"] - 265,
                    "font_family": design.typography["zh"]["cta"]["font_family"],
                    "font_size": design.typography["zh"]["cta"]["font_size"],
                    "color": design.colors["text_white"],
                    "alignment": "center"
                }
            ],
            "variants": {
                lang: {
                    "title": design.copy[lang]["title"],
                    "subtitle": design.copy[lang]["subtitle"],
                    "cta": design.copy[lang]["cta"]
                }
                for lang in design.languages if lang in design.copy
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
        
        return spec


if __name__ == "__main__":
    # 测试
    engine = DesignEngine("config/design_rules.json")
    
    design = engine.generate_design(
        theme="新用户奖励",
        amount="100K",
        currency="₫",
        position="MA",
        languages=["zh", "en", "id", "th", "vi"]
    )
    
    print(f"设计ID: {design.design_id}")
    print(f"预期CTR: {design.expected_ctr}%")
    print(f"布局类型: {design.layout_type}")
    print(f"稳定性: {design.stability_level}")
    print(f"主色: {design.colors['primary']}")
    print(f"文案: {design.copy['zh']}")
