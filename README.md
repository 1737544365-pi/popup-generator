# 🎯 智能弹窗生成器 (PopupGen)

基于历史高点击数据，自动生成优化弹窗设计的工作流系统。

## ✨ 功能特性

- **智能设计生成** - 输入主题和金额，自动生成基于历史高点击数据的设计方案
- **多语言支持** - 自动生成东南亚6种语言版本 (中/英/印尼/泰/越/马/菲)
- **CTR预测** - 基于历史数据预测新设计的点击率
- **PSD输出** - 生成Photoshop脚本，设计师可直接使用
- **Web界面** - 可视化操作，无需编程知识

## 🚀 快速开始

### 1. 安装依赖

```bash
cd popup-generator
pip install -r requirements.txt
```

### 2. 启动Web界面

```bash
cd web
python app.py
```

访问 http://localhost:5000

### 3. 使用API生成

```python
from src.generators.design_engine import DesignEngine

engine = DesignEngine("config/design_rules.json")

# 生成弹窗设计
design = engine.generate_design(
    theme="新用户奖励",
    amount="100K",
    currency="₫",
    position="MA",
    languages=["zh", "en", "id", "th", "vi"]
)

print(f"设计ID: {design.design_id}")
print(f"预期CTR: {design.expected_ctr}%")
print(f"配色方案: {design.colors}")

# 导出设计规范
engine.export_design_spec(design, "output/spec.json")
```

## 📊 数据驱动的设计规则

基于你的历史数据分析，系统内置了以下优化规则：

### 高点击特征
- **券类弹窗** - 平均CTR 46.3%
- **高稳定性设计** - 平均CTR 49.7%
- **MA位置** - 平均CTR 37.4%

### 设计禁忌
- ❌ 避免冷色调 (蓝色调CTR降低15%)
- ❌ 避免层级过多 (用户阅读成本上升)
- ❌ 避免过度游戏化 (平台化设计更优)

## 🎨 生成内容

每次生成会输出以下文件：

1. **设计规范 JSON** - 完整的图层、颜色、字体规范
2. **PS脚本 JSX** - 可在Photoshop中直接运行生成PSD
3. **预览图 PNG** - 设计效果预览
4. **说明文档 MD** - 设计说明和多语言文案

## 📁 项目结构

```
popup-generator/
├── config/
│   └── design_rules.json      # 设计规则配置
├── src/
│   ├── generators/
│   │   ├── design_engine.py   # 设计生成引擎
│   │   └── psd_generator.py   # PSD生成器
│   └── parsers/
│       └── word_analyzer.py   # Word数据分析器
├── web/
│   ├── app.py                 # Flask应用
│   └── templates/
│       └── index.html         # Web界面
├── output/
│   ├── specs/                 # 设计规范
│   ├── psd/                   # PSD相关文件
│   └── preview/               # 预览图
└── requirements.txt
```

## 🔧 自定义配置

编辑 `config/design_rules.json` 可自定义：

- **颜色策略** - 高点击颜色、避免颜色
- **布局规则** - 推荐布局类型
- **字体配置** - 各语言字体设置
- **尺寸预设** - 不同平台尺寸

## 📈 工作流程

```
输入主题+金额
      ↓
分析历史数据
      ↓
选择高点击配色
      ↓
生成布局方案
      ↓
预测CTR
      ↓
输出PSD+规范
```

## 🌟 核心洞察

基于你的数据分析：

1. **平台化去游戏化** - 弱化游戏元素，突出权益，CTR可达49.7%
2. **大面额权益展示** - 直观展示权益价值，最高CTR 54%
3. **避免审美疲劳** - 同一设计4-6周后需更新
4. **短期场景化** - 配合大促主题，春日/马戏团皮肤达48-54%

## 🤝 使用建议

- **长期投放** - 选择MA位置 + 高稳定性设计
- **短期活动** - 选择HP位置 + 场景化皮肤
- **多语言** - 优先支持越南、印尼、泰国市场
- **A/B测试** - 每次更新保留30%旧版对照

## 📄 License

MIT License
