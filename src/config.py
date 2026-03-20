"""
配置文件
定义系统参数、KPI指标、区域信息等
"""

# 文件路径配置
import os

# 获取项目根目录（根据脚本位置自动计算）
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)

PATH_CONFIG = {
    "raw_data_dir": os.path.join(project_root, "data", "raw"),      # 原始数据目录
    "processed_data_dir": os.path.join(project_root, "data", "processed"),  # 处理后数据目录
    "reports_dir": os.path.join(project_root, "reports"),        # 报表输出目录
    "templates_dir": os.path.join(project_root, "templates"),    # 模板目录
}

# 进销存系统导出的文件名模式
FILE_PATTERNS = {
    "sales_detail": "*销售明细表*.*",      # 销售明细表（支持xlsx和csv）
    "delivery_progress": "*提货进度表*.*",  # 提货进度表（支持xlsx和csv）
}

# 区域配置（佛山4个区）
REGIONS = {
    "禅城区": {"code": "01", "办事处数量": 8},
    "南海区": {"code": "02", "办事处数量": 10},
    "顺德区": {"code": "03", "办事处数量": 9},
    "三水区": {"code": "04", "办事处数量": 6},
}

# KPI指标定义
KPI_CONFIG = {
    "sales_target": {
        "name": "销售目标",
        "description": "月度销售目标金额",
        "unit": "万元",
        "weight": 0.4,
    },
    "delivery_rate": {
        "name": "提货完成率",
        "description": "实际提货量/目标提货量",
        "unit": "%",
        "weight": 0.3,
    },
    "growth_rate": {
        "name": "同比增长率",
        "description": "同比去年同期增长率",
        "unit": "%",
        "weight": 0.2,
    },
    "customer_satisfaction": {
        "name": "客户满意度",
        "description": "客户满意度评分",
        "unit": "分",
        "weight": 0.1,
    },
}

# 报表配置
REPORT_CONFIG = {
    "daily_report": {
        "name": "日报表",
        "frequency": "daily",
        "include_charts": ["sales_trend", "delivery_progress"],
    },
    "weekly_report": {
        "name": "周报表",
        "frequency": "weekly",
        "include_charts": ["sales_trend", "regional_comparison", "top_offices"],
    },
    "monthly_report": {
        "name": "月报表",
        "frequency": "monthly",
        "include_charts": ["sales_trend", "regional_comparison", "kpi_dashboard", "trend_analysis"],
    },
}

# 预警阈值配置
ALERT_THRESHOLDS = {
    "delivery_rate_low": 80,      # 提货完成率低于80%预警
    "sales_growth_negative": -5,  # 销售增长率低于-5%预警
    "target_achievement_low": 70, # 目标达成率低于70%预警
}

# 数据列映射（根据实际导出文件调整）
COLUMN_MAPPING = {
    "sales_detail": {
        "date": "日期",
        "region": "区域",
        "office": "办事处",
        "product": "产品",
        "quantity": "数量",
        "amount": "金额",
        "customer": "客户",
    },
    "delivery_progress": {
        "date": "日期",
        "region": "区域",
        "office": "办事处",
        "target_quantity": "目标数量",
        "actual_quantity": "实际数量",
        "progress_rate": "完成率",
    },
}

# 工作节奏配置
WORK_RHYTHM = {
    "daily_tasks": [
        "导出销售明细表和提货进度表",
        "运行数据处理脚本",
        "查看日报表和异常预警",
        "跟进重点办事处",
    ],
    "weekly_tasks": [
        "汇总周度数据",
        "分析周度趋势",
        "召开办事处周会",
        "制定下周计划",
    ],
    "monthly_tasks": [
        "汇总月度数据",
        "生成月度分析报告",
        "召开月度总结会",
        "制定下月目标和计划",
    ],
}