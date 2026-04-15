#!/usr/bin/env python3
"""
PSD生成器
基于设计规范生成Photoshop文件
"""

import json
import os
from typing import Dict, List, Optional
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import struct


class PSDGenerator:
    """PSD文件生成器"""
    
    def __init__(self, output_dir: str = "output/psd"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_from_spec(self, spec_path: str, output_name: Optional[str] = None) -> str:
        """
        从设计规范生成PSD文件
        
        Args:
            spec_path: 设计规范JSON路径
            output_name: 输出文件名
        
        Returns:
            生成的PSD文件路径
        """
        with open(spec_path, 'r', encoding='utf-8') as f:
            spec = json.load(f)
        
        if output_name is None:
            output_name = spec["design_id"]
        
        output_path = os.path.join(self.output_dir, f"{output_name}.psd")
        
        # 由于纯Python生成复杂PSD较困难
        # 这里生成PNG预览 + PSD脚本 + 设计规范
        # 实际PSD可通过Photoshop脚本生成
        
        # 1. 生成PNG预览
        png_path = self._generate_png_preview(spec)
        
        # 2. 生成Photoshop JSX脚本
        jsx_path = self._generate_photoshop_script(spec, output_path)
        
        # 3. 生成设计说明文档
        readme_path = self._generate_design_readme(spec)
        
        print(f"✅ 生成完成:")
        print(f"   预览图: {png_path}")
        print(f"   PS脚本: {jsx_path}")
        print(f"   说明文档: {readme_path}")
        
        return output_path
    
    def _generate_png_preview(self, spec: Dict) -> str:
        """生成PNG预览图"""
        canvas = spec["canvas"]
        width = canvas["width"]
        height = canvas["height"]
        
        # 创建画布
        img = Image.new('RGB', (width, height), canvas["background_color"])
        draw = ImageDraw.Draw(img)
        
        # 绘制各图层
        for layer in spec.get("layers", []):
            self._draw_layer(draw, layer, width, height)
        
        # 保存
        output_path = os.path.join(self.output_dir.replace("/psd", "/preview"), f"{spec['design_id']}_preview.png")
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        img.save(output_path, "PNG")
        
        return output_path
    
    def _draw_layer(self, draw: ImageDraw, layer: Dict, canvas_width: int, canvas_height: int):
        """绘制单个图层"""
        layer_type = layer.get("type", "")
        
        if layer_type == "rectangle":
            self._draw_rectangle(draw, layer)
        elif layer_type == "rounded_rectangle":
            self._draw_rounded_rectangle(draw, layer)
        elif layer_type == "text":
            self._draw_text(draw, layer)
    
    def _draw_rectangle(self, draw: ImageDraw, layer: Dict):
        """绘制矩形"""
        x1 = layer["x"]
        y1 = layer["y"]
        x2 = x1 + layer["width"]
        y2 = y1 + layer["height"]
        
        draw.rectangle([x1, y1, x2, y2], fill=layer.get("fill", "#FFFFFF"))
    
    def _draw_rounded_rectangle(self, draw: ImageDraw, layer: Dict):
        """绘制圆角矩形"""
        x1 = layer["x"]
        y1 = layer["y"]
        x2 = x1 + layer["width"]
        y2 = y1 + layer["height"]
        radius = layer.get("corner_radius", 0)
        
        # 简化为普通矩形 (PIL的rounded_rectangle需要较新版本)
        draw.rectangle([x1, y1, x2, y2], fill=layer.get("fill", "#FFFFFF"))
        
        # 添加圆角效果 (简化版)
        if radius > 0:
            # 绘制四个角的圆弧
            self._draw_corner(draw, x1, y1, radius, layer.get("fill", "#FFFFFF"), "tl")
            self._draw_corner(draw, x2, y1, radius, layer.get("fill", "#FFFFFF"), "tr")
            self._draw_corner(draw, x1, y2, radius, layer.get("fill", "#FFFFFF"), "bl")
            self._draw_corner(draw, x2, y2, radius, layer.get("fill", "#FFFFFF"), "br")
    
    def _draw_corner(self, draw: ImageDraw, x: int, y: int, radius: int, color: str, position: str):
        """绘制圆角 (简化)"""
        # 这里简化处理，实际可用椭圆绘制
        pass
    
    def _draw_text(self, draw: ImageDraw, layer: Dict):
        """绘制文字"""
        content = layer.get("content", "")
        x = layer["x"]
        y = layer["y"]
        color = layer.get("color", "#000000")
        
        # 尝试加载字体，失败则使用默认字体
        font_size = int(layer.get("font_size", 24))
        try:
            font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", font_size)
        except:
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
            except:
                font = ImageFont.load_default()
        
        # 计算文字位置 (居中)
        alignment = layer.get("alignment", "left")
        if alignment == "center":
            bbox = draw.textbbox((0, 0), content, font=font)
            text_width = bbox[2] - bbox[0]
            x = x - text_width // 2
        
        draw.text((x, y), content, fill=color, font=font)
    
    def _generate_photoshop_script(self, spec: Dict, output_path: str) -> str:
        """生成Photoshop JSX脚本"""
        
        jsx_content = f'''// Photoshop JSX Script
// Generated for: {spec['design_id']}
// Expected CTR: {spec['metadata']['expected_ctr']}%

#target photoshop

function createPopup() {{
    // 文档设置
    var docWidth = {spec['canvas']['width']};
    var docHeight = {spec['canvas']['height']};
    var bgColor = "{spec['canvas']['background_color']}";
    
    // 创建文档
    var doc = app.documents.add(docWidth, docHeight, 72, "{spec['design_id']}", NewDocumentMode.RGB);
    
    // 创建背景图层
    var bgLayer = doc.artLayers.add();
    bgLayer.name = "Background";
    bgLayer.kind = LayerKind.NORMAL;
    
    // 填充背景色
    var bgColorRGB = hexToRgb(bgColor);
    doc.selection.selectAll();
    doc.selection.fill(bgColorRGB);
    doc.selection.deselect();
    
    // 创建弹窗卡片
    var cardLayer = createRoundedRectangle(
        "Card Background",
        40, 200,
        docWidth - 80, docHeight - 400,
        24,
        "#FFFFFF"
    );
    
    // 创建标题文字
    var titleLayer = createTextLayer(
        "Title",
        "{spec['variants']['zh']['title']}",
        docWidth / 2, 350,
        "PingFang SC",
        48,
        "#1A1A1A"
    );
    
    // 创建CTA按钮
    var ctaBgLayer = createRoundedRectangle(
        "CTA Button BG",
        80, docHeight - 300,
        docWidth - 160, 100,
        50,
        "#FF6B35"
    );
    
    var ctaTextLayer = createTextLayer(
        "CTA Text",
        "{spec['variants']['zh']['cta']}",
        docWidth / 2, docHeight - 265,
        "PingFang SC",
        32,
        "#FFFFFF"
    );
    
    // 保存PSD
    var saveFile = new File("{output_path}");
    var psdOptions = new PhotoshopSaveOptions();
    psdOptions.embedColorProfile = true;
    psdOptions.maximizeCompatibility = true;
    doc.saveAs(saveFile, psdOptions, true);
    
    alert("弹窗设计已生成!\\n设计ID: {spec['design_id']}\\n预期CTR: {spec['metadata']['expected_ctr']}%");
}}

function createRoundedRectangle(name, x, y, width, height, radius, color) {{
    var layer = app.activeDocument.artLayers.add();
    layer.name = name;
    
    // 创建圆角矩形路径并填充
    var shapeLayer = app.activeDocument.pathItems.add();
    // ... 路径绘制代码
    
    var rgbColor = hexToRgb(color);
    app.activeDocument.selection.fill(rgbColor);
    
    return layer;
}}

function createTextLayer(name, text, x, y, font, size, color) {{
    var layer = app.activeDocument.artLayers.add();
    layer.name = name;
    layer.kind = LayerKind.TEXT;
    
    var textItem = layer.textItem;
    textItem.contents = text;
    textItem.position = [x, y];
    textItem.size = size;
    textItem.font = font;
    textItem.color = hexToRgb(color);
    textItem.justification = Justification.CENTER;
    
    return layer;
}}

function hexToRgb(hex) {{
    var r = parseInt(hex.slice(1, 3), 16);
    var g = parseInt(hex.slice(3, 5), 16);
    var b = parseInt(hex.slice(5, 7), 16);
    var rgb = new SolidColor();
    rgb.rgb.red = r;
    rgb.rgb.green = g;
    rgb.rgb.blue = b;
    return rgb;
}}

// 执行
createPopup();
'''
        
        jsx_path = os.path.join(self.output_dir, f"{spec['design_id']}_generator.jsx")
        with open(jsx_path, 'w', encoding='utf-8') as f:
            f.write(jsx_content)
        
        return jsx_path
    
    def _generate_design_readme(self, spec: Dict) -> str:
        """生成设计说明文档"""
        
        readme = f"""# 弹窗设计规范 - {spec['design_id']}

## 基本信息
- **设计ID**: {spec['design_id']}
- **创建时间**: {spec['metadata']['created_at']}
- **预期CTR**: {spec['metadata']['expected_ctr']}%
- **主题**: {spec['metadata']['theme']}

## 画布规格
- **尺寸**: {spec['canvas']['width']} x {spec['canvas']['height']} px
- **背景色**: {spec['canvas']['background_color']}

## 图层结构
"""
        
        for layer in spec.get("layers", []):
            readme += f"\n### {layer['name']}\n"
            readme += f"- **类型**: {layer.get('type', 'unknown')}\n"
            if 'content' in layer:
                readme += f"- **内容**: {layer['content']}\n"
            if 'fill' in layer:
                readme += f"- **填充**: {layer['fill']}\n"
            readme += f"- **位置**: ({layer.get('x', 0)}, {layer.get('y', 0)})\n"
        
        readme += "\n## 多语言版本\n"
        for lang, content in spec.get("variants", {}).items():
            readme += f"\n### {lang.upper()}\n"
            readme += f"- **标题**: {content.get('title', '')}\n"
            readme += f"- **副标题**: {content.get('subtitle', '')}\n"
            readme += f"- **CTA**: {content.get('cta', '')}\n"
        
        readme_path = os.path.join(self.output_dir, f"{spec['design_id']}_README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme)
        
        return readme_path
    
    def batch_generate(
        self,
        designs: List[Dict],
        base_output_name: str = "popup_batch"
    ) -> List[str]:
        """批量生成PSD"""
        generated = []
        
        for i, design_config in enumerate(designs):
            spec_path = f"/tmp/design_spec_{i}.json"
            with open(spec_path, 'w', encoding='utf-8') as f:
                json.dump(design_config, f, ensure_ascii=False, indent=2)
            
            output = self.generate_from_spec(spec_path, f"{base_output_name}_{i+1}")
            generated.append(output)
        
        return generated


if __name__ == "__main__":
    # 测试
    generator = PSDGenerator()
    
    # 示例设计规范
    test_spec = {
        "design_id": "POP2604141234",
        "metadata": {
            "created_at": "2026-04-14T10:00:00",
            "version": "1.0",
            "theme": "新用户奖励",
            "expected_ctr": 42.5
        },
        "canvas": {
            "width": 1080,
            "height": 1920,
            "background_color": "#FFFFFF"
        },
        "layers": [
            {
                "name": "background",
                "type": "rectangle",
                "fill": "#FFFFFF",
                "x": 0,
                "y": 0,
                "width": 1080,
                "height": 1920
            },
            {
                "name": "title",
                "type": "text",
                "content": "新用户专享",
                "x": 540,
                "y": 350,
                "font_size": 48,
                "color": "#1A1A1A",
                "alignment": "center"
            }
        ],
        "variants": {
            "zh": {"title": "新用户专享", "subtitle": "100K ₫ 奖励", "cta": "立即领取"},
            "en": {"title": "New User Reward", "subtitle": "Get 100K ₫", "cta": "Claim Now"}
        }
    }
    
    with open("/tmp/test_spec.json", 'w') as f:
        json.dump(test_spec, f)
    
    generator.generate_from_spec("/tmp/test_spec.json")
