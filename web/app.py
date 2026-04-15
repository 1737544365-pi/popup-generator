#!/usr/bin/env python3
"""
弹窗生成器 Web 界面
Flask应用 - 输入主题金额即可生成弹窗设计
"""

import os
import sys
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file

# 添加父目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.generators.design_engine import DesignEngine
from src.generators.psd_generator import PSDGenerator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# 初始化引擎
DESIGN_ENGINE = DesignEngine("config/design_rules.json")
PSD_GENERATOR = PSDGenerator("output/psd")


@app.route('/health')
def health():
    """健康检查"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_popup():
    """生成弹窗API"""
    try:
        data = request.json
        
        # 获取参数
        theme = data.get('theme', '新用户奖励')
        amount = data.get('amount', '100K')
        currency = data.get('currency', '₫')
        position = data.get('position', 'MA')
        languages = data.get('languages', ['zh', 'en', 'id', 'th', 'vi'])
        size_preset = data.get('size_preset', 'mobile_full')
        
        # 生成设计
        design = DESIGN_ENGINE.generate_design(
            theme=theme,
            amount=amount,
            currency=currency,
            position=position,
            languages=languages,
            size_preset=size_preset
        )
        
        # 导出设计规范
        spec_path = f"output/specs/{design.design_id}_spec.json"
        os.makedirs(os.path.dirname(spec_path), exist_ok=True)
        spec = DESIGN_ENGINE.export_design_spec(design, spec_path)
        
        # 生成PSD相关文件
        psd_files = PSD_GENERATOR.generate_from_spec(spec_path, design.design_id)
        
        # 构建响应
        response = {
            "success": True,
            "design_id": design.design_id,
            "expected_ctr": design.expected_ctr,
            "layout_type": design.layout_type,
            "stability_level": design.stability_level,
            "colors": design.colors,
            "copy": design.copy,
            "files": {
                "spec": spec_path,
                "preview": f"output/preview/{design.design_id}_preview.png",
                "psd_script": f"output/psd/{design.design_id}_generator.jsx",
                "readme": f"output/psd/{design.design_id}_README.md"
            },
            "design_insights": generate_insights(design)
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/batch_generate', methods=['POST'])
def batch_generate():
    """批量生成弹窗"""
    try:
        data = request.json
        configs = data.get('configs', [])
        
        results = []
        for config in configs:
            design = DESIGN_ENGINE.generate_design(**config)
            spec_path = f"output/specs/{design.design_id}_spec.json"
            os.makedirs(os.path.dirname(spec_path), exist_ok=True)
            DESIGN_ENGINE.export_design_spec(design, spec_path)
            PSD_GENERATOR.generate_from_spec(spec_path, design.design_id)
            
            results.append({
                "design_id": design.design_id,
                "theme": design.theme,
                "expected_ctr": design.expected_ctr
            })
        
        return jsonify({
            "success": True,
            "results": results
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/design_rules')
def get_design_rules():
    """获取设计规则"""
    return jsonify(DESIGN_ENGINE.rules)


@app.route('/api/history')
def get_history():
    """获取生成历史"""
    specs_dir = "output/specs"
    if not os.path.exists(specs_dir):
        return jsonify([])
    
    history = []
    for filename in sorted(os.listdir(specs_dir), reverse=True)[:20]:
        if filename.endswith('_spec.json'):
            with open(os.path.join(specs_dir, filename), 'r') as f:
                spec = json.load(f)
                history.append({
                    "design_id": spec['design_id'],
                    "theme": spec['metadata']['theme'],
                    "expected_ctr": spec['metadata']['expected_ctr'],
                    "created_at": spec['metadata']['created_at']
                })
    
    return jsonify(history)


@app.route('/download/<design_id>')
def download_file(design_id):
    """下载文件"""
    file_type = request.args.get('type', 'spec')
    
    if file_type == 'spec':
        path = f"output/specs/{design_id}_spec.json"
    elif file_type == 'jsx':
        path = f"output/psd/{design_id}_generator.jsx"
    elif file_type == 'readme':
        path = f"output/psd/{design_id}_README.md"
    else:
        return jsonify({"error": "Invalid file type"}), 400
    
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    else:
        return jsonify({"error": "File not found"}), 404


def generate_insights(design) -> list:
    """生成设计洞察"""
    insights = []
    
    # CTR预测洞察
    if design.expected_ctr >= 45:
        insights.append({
            "type": "success",
            "icon": "🎯",
            "title": "高点击预测",
            "message": f"预期CTR {design.expected_ctr}%，属于高点击设计"
        })
    elif design.expected_ctr >= 35:
        insights.append({
            "type": "info",
            "icon": "📊",
            "title": "良好表现",
            "message": f"预期CTR {design.expected_ctr}%，达到基准线以上"
        })
    
    # 布局建议
    if design.layout_type == "中心聚焦型":
        insights.append({
            "type": "tip",
            "icon": "🎨",
            "title": "布局策略",
            "message": "采用中心聚焦布局，视觉焦点强制引导至权益信息"
        })
    elif design.layout_type == "大额权益型":
        insights.append({
            "type": "tip",
            "icon": "💰",
            "title": "权益突出",
            "message": "大面额权益突出展示，强化价值感知"
        })
    
    # 稳定性建议
    if design.stability_level == "high":
        insights.append({
            "type": "success",
            "icon": "✅",
            "title": "长期稳定",
            "message": "高稳定性设计，适合长期投放，数据持久性好"
        })
    elif design.stability_level == "low":
        insights.append({
            "type": "warning",
            "icon": "⚡",
            "title": "短期爆发",
            "message": "短期活动设计，建议配合大促使用，注意生命周期管理"
        })
    
    # 颜色建议
    insights.append({
        "type": "tip",
        "icon": "🎨",
        "title": "配色方案",
        "message": f"主色 {design.colors['primary']} 基于历史高点击数据选择"
    })
    
    return insights


if __name__ == '__main__':
    # 确保输出目录存在
    os.makedirs("output/specs", exist_ok=True)
    os.makedirs("output/psd", exist_ok=True)
    os.makedirs("output/preview", exist_ok=True)
    
    print("🚀 弹窗生成器启动!")
    print("📱 访问: http://localhost:5000")
    print("")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
