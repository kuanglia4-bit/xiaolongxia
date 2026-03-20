# 安装说明

## 系统要求
- Windows 10/11
- Python 3.8 或更高版本

## 安装步骤

### 1. 安装Python
如果尚未安装Python，请按以下步骤操作：

1. 访问 [Python官网](https://www.python.org/downloads/)
2. 下载Python 3.8或更高版本
3. 运行安装程序，**务必勾选 "Add Python to PATH"**
4. 完成安装

### 2. 验证Python安装
打开命令提示符（CMD），输入：
```bash
python --version
```
如果显示Python版本号，说明安装成功。

### 3. 安装依赖包
在命令提示符中运行以下命令：
```bash
pip install pandas openpyxl jinja2
```

### 4. 配置项目
1. 将本项目文件夹复制到合适的位置（如 `D:\其他文件\clade相关\职能平台管理`）
2. 双击运行 `开始.bat` 文件

## 项目结构说明

```
职能平台管理/
├── 开始.bat                 # 快速启动脚本（推荐使用）
├── README.md               # 项目说明
├── INSTALL.md              # 安装说明（本文件）
├── src/                    # 源代码
│   ├── main.py             # 主程序
│   ├── data_processing.py  # 数据处理模块
│   ├── report_generator.py # 报表生成模块
│   └── config.py           # 配置文件
├── data/                   # 数据文件
│   ├── raw/                # 原始数据（从进销存系统导出）
│   └── processed/          # 处理后的数据
├── reports/                # 生成的报表
└── templates/              # HTML模板
```

## 使用流程

### 第一次使用
1. **准备数据**：从进销存系统导出销售明细表和提货进度表
2. **放入数据**：将导出的Excel文件放入 `data/raw/` 目录
3. **运行程序**：双击 `开始.bat`，选择操作

### 每日工作流程
1. 从进销存系统导出当天的销售明细表和提货进度表
2. 将文件放入 `data/raw/` 目录（覆盖旧文件或保留历史）
3. 双击 `开始.bat`，选择 "5. 处理数据并生成日报表"
4. 在浏览器中打开 `reports/dashboard_daily_*.html` 查看看板

### 周度/月度工作流程
1. 按照每日流程处理数据
2. 在 `开始.bat` 中选择对应的周报表或月报表选项
3. 查看生成的Excel报表和HTML看板

## 数据文件格式要求

### 销售明细表
Excel文件应包含以下列（列名可以自定义，在 `config.py` 中配置映射）：
- 日期
- 区域
- 办事处
- 产品
- 数量
- 金额
- 客户

### 提货进度表
Excel文件应包含以下列：
- 日期
- 区域
- 办事处
- 目标数量
- 实际数量
- 完成率（可选，系统会自动计算）

## 常见问题

### Q1: 运行时提示"未找到Python"
A: 请确保Python已安装并添加到PATH环境变量。可以尝试在命令提示符中运行 `python --version` 验证。

### Q2: 提示"ModuleNotFoundError"
A: 请运行 `pip install pandas openpyxl jinja2` 安装依赖包。

### Q3: 数据文件找不到
A: 请确保Excel文件已放入 `data/raw/` 目录，且文件名符合要求（如"销售明细表_20240319.xlsx"）。

### Q4: 如何修改配置
A: 编辑 `src/config.py` 文件，修改对应的配置项后保存即可。

## 技术支持
如有问题，请检查以下内容：
1. Python版本是否符合要求
2. 依赖包是否已正确安装
3. 数据文件格式是否正确
4. 配置文件是否正确设置