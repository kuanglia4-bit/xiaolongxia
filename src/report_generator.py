"""
报表生成模块
负责生成Excel报表和HTML可视化看板
"""

import pandas as pd
import os
import json
from datetime import datetime
from jinja2 import Template
import config


class ReportGenerator:
    """报表生成器"""

    def __init__(self):
        self.processed_data_dir = config.PATH_CONFIG["processed_data_dir"]
        self.reports_dir = config.PATH_CONFIG["reports_dir"]
        self.templates_dir = config.PATH_CONFIG["templates_dir"]

        # 确保目录存在
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.templates_dir, exist_ok=True)

    def load_latest_processed_data(self):
        """
        加载最新的处理后数据
        Returns:
            tuple: (sales_df, delivery_df, kpi, alerts)
        """
        # 查找最新的处理后文件
        import glob

        sales_files = glob.glob(os.path.join(self.processed_data_dir, 'sales_processed_*.csv'))
        delivery_files = glob.glob(os.path.join(self.processed_data_dir, 'delivery_processed_*.csv'))
        kpi_files = glob.glob(os.path.join(self.processed_data_dir, 'kpi_*.json'))
        alerts_files = glob.glob(os.path.join(self.processed_data_dir, 'alerts_*.json'))

        if not sales_files and not delivery_files:
            print("未找到处理后的数据文件")
            return None, None, None, None

        # 按修改时间排序，获取最新的文件
        sales_df = None
        delivery_df = None
        kpi = {}
        alerts = []

        if sales_files:
            latest_sales = sorted(sales_files, key=os.path.getmtime, reverse=True)[0]
            sales_df = pd.read_csv(latest_sales, encoding='utf-8-sig')
            if 'date' in sales_df.columns:
                sales_df['date'] = pd.to_datetime(sales_df['date'])

        if delivery_files:
            latest_delivery = sorted(delivery_files, key=os.path.getmtime, reverse=True)[0]
            delivery_df = pd.read_csv(latest_delivery, encoding='utf-8-sig')
            if 'date' in delivery_df.columns:
                delivery_df['date'] = pd.to_datetime(delivery_df['date'])

        if kpi_files:
            latest_kpi = sorted(kpi_files, key=os.path.getmtime, reverse=True)[0]
            with open(latest_kpi, 'r', encoding='utf-8') as f:
                kpi = json.load(f)

        if alerts_files:
            latest_alerts = sorted(alerts_files, key=os.path.getmtime, reverse=True)[0]
            with open(latest_alerts, 'r', encoding='utf-8') as f:
                alerts = json.load(f)

        return sales_df, delivery_df, kpi, alerts

    def generate_excel_report(self, sales_df, delivery_df, kpi, report_type='daily'):
        """
        生成Excel报表
        Args:
            sales_df: 销售数据
            delivery_df: 提货进度数据
            kpi: KPI指标
            report_type: 报表类型（daily/weekly/monthly）
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{report_type}_report_{timestamp}.xlsx"
        filepath = os.path.join(self.reports_dir, filename)

        print(f"生成Excel报表: {filepath}")

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # 销售数据表
            if sales_df is not None:
                sales_sheet = sales_df.copy()
                # 按区域汇总
                if 'region' in sales_sheet.columns and 'amount' in sales_sheet.columns:
                    region_summary = sales_sheet.groupby('region')['amount'].sum().sort_values(ascending=False)
                    region_summary_df = pd.DataFrame({
                        '区域': region_summary.index,
                        '销售总额(元)': region_summary.values,
                        '占比(%)': (region_summary / region_summary.sum() * 100).round(2)
                    })
                    region_summary_df.to_excel(writer, sheet_name='区域销售汇总', index=False)

                # 按办事处汇总
                if 'office' in sales_sheet.columns and 'amount' in sales_sheet.columns:
                    office_summary = sales_sheet.groupby('office')['amount'].sum().sort_values(ascending=False)
                    office_summary_df = pd.DataFrame({
                        '办事处': office_summary.index,
                        '销售总额(元)': office_summary.values,
                    })
                    office_summary_df.to_excel(writer, sheet_name='办事处销售排名', index=False)

                # 原始销售数据
                sales_sheet.to_excel(writer, sheet_name='销售明细', index=False)

            # 提货进度表
            if delivery_df is not None:
                delivery_sheet = delivery_df.copy()
                # 按区域汇总
                if 'region' in delivery_sheet.columns:
                    region_delivery = delivery_sheet.groupby('region').agg({
                        'target_quantity': 'sum',
                        'actual_quantity': 'sum',
                    })
                    region_delivery['完成率(%)'] = (region_delivery['actual_quantity'] / region_delivery['target_quantity'] * 100).round(2)
                    region_delivery.to_excel(writer, sheet_name='区域提货汇总')

                # 原始提货数据
                delivery_sheet.to_excel(writer, sheet_name='提货进度明细', index=False)

            # KPI指标表
            if kpi:
                kpi_data = []
                for key, value in kpi.items():
                    if isinstance(value, (int, float)):
                        kpi_data.append({'指标': key, '数值': value})
                if kpi_data:
                    kpi_df = pd.DataFrame(kpi_data)
                    kpi_df.to_excel(writer, sheet_name='KPI指标', index=False)

        print(f"Excel报表生成完成: {filename}")
        return filepath

    def generate_html_dashboard(self, sales_df, delivery_df, kpi, alerts, report_type='daily'):
        """
        生成HTML可视化看板
        Args:
            sales_df: 销售数据
            delivery_df: 提货进度数据
            kpi: KPI指标
            alerts: 预警信息
            report_type: 报表类型
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"dashboard_{report_type}_{timestamp}.html"
        filepath = os.path.join(self.reports_dir, filename)

        print(f"生成HTML看板: {filepath}")

        # 准备看板数据
        dashboard_data = {
            'title': f'佛山职能平台 - {report_type.upper()}看板',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'report_type': report_type,
        }

        # KPI卡片数据
        kpi_cards = []
        if kpi:
            # 销售总额
            if 'total_sales' in kpi:
                kpi_cards.append({
                    'name': '销售总额',
                    'value': f"{kpi['total_sales']:.2f}",
                    'unit': kpi.get('total_sales_unit', ''),
                    'icon': '💰',
                })
            # 提货完成率
            if 'avg_delivery_rate' in kpi:
                kpi_cards.append({
                    'name': '平均提货完成率',
                    'value': f"{kpi['avg_delivery_rate']:.2f}",
                    'unit': kpi.get('avg_delivery_rate_unit', ''),
                    'icon': '📦',
                })

        dashboard_data['kpi_cards'] = kpi_cards

        # 区域销售排名
        region_ranking = []
        if kpi and 'region_ranking' in kpi:
            for region, amount in kpi['region_ranking'].items():
                region_ranking.append({
                    'region': region,
                    'amount': f"{amount/10000:.2f}万",
                })
        dashboard_data['region_ranking'] = region_ranking

        # 办事处销售排名
        office_ranking = []
        if kpi and 'office_ranking' in kpi:
            for i, (office, amount) in enumerate(kpi['office_ranking'].items(), 1):
                office_ranking.append({
                    'rank': i,
                    'office': office,
                    'amount': f"{amount/10000:.2f}万",
                })
        dashboard_data['office_ranking'] = office_ranking

        # 预警信息
        dashboard_data['alerts'] = alerts if alerts else []

        # 生成HTML
        html_template = self._get_html_template()
        template = Template(html_template)
        html_content = template.render(**dashboard_data)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"HTML看板生成完成: {filename}")
        return filepath

    def _get_html_template(self):
        """
        获取HTML模板
        Returns:
            str: HTML模板字符串
        """
        return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            background-color: #f5f5f5;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .header h1 {
            font-size: 24px;
            margin-bottom: 5px;
        }
        .header .timestamp {
            font-size: 14px;
            opacity: 0.8;
        }
        .kpi-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .kpi-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        .kpi-card .icon {
            font-size: 30px;
            margin-bottom: 10px;
        }
        .kpi-card .name {
            font-size: 14px;
            color: #666;
            margin-bottom: 5px;
        }
        .kpi-card .value {
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }
        .kpi-card .unit {
            font-size: 12px;
            color: #999;
        }
        .section {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .section-title {
            font-size: 18px;
            font-weight: bold;
            margin-bottom: 15px;
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        .ranking-list {
            list-style: none;
        }
        .ranking-item {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #eee;
        }
        .ranking-item:last-child {
            border-bottom: none;
        }
        .rank {
            font-weight: bold;
            color: #667eea;
            width: 30px;
        }
        .region, .office {
            flex: 1;
        }
        .amount {
            font-weight: bold;
            color: #333;
        }
        .alert-container {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .alert-item {
            padding: 10px 15px;
            border-radius: 5px;
            font-size: 14px;
        }
        .alert-warning {
            background-color: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }
        .alert-danger {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .alert-success {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .no-data {
            text-align: center;
            color: #999;
            padding: 20px;
        }
        @media (max-width: 768px) {
            .kpi-container {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{ title }}</h1>
        <div class="timestamp">更新时间: {{ timestamp }}</div>
    </div>

    <!-- KPI卡片 -->
    <div class="kpi-container">
        {% for card in kpi_cards %}
        <div class="kpi-card">
            <div class="icon">{{ card.icon }}</div>
            <div class="name">{{ card.name }}</div>
            <div class="value">{{ card.value }}</div>
            <div class="unit">{{ card.unit }}</div>
        </div>
        {% endfor %}
    </div>

    <!-- 预警信息 -->
    {% if alerts %}
    <div class="section">
        <div class="section-title">⚠️ 预警信息</div>
        <div class="alert-container">
            {% for alert in alerts %}
            <div class="alert-item alert-{{ alert.level }}">
                {{ alert.message }}
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- 区域销售排名 -->
    <div class="section">
        <div class="section-title">📊 区域销售排名</div>
        {% if region_ranking %}
        <ul class="ranking-list">
            {% for item in region_ranking %}
            <li class="ranking-item">
                <span class="region">{{ item.region }}</span>
                <span class="amount">{{ item.amount }}</span>
            </li>
            {% endfor %}
        </ul>
        {% else %}
        <div class="no-data">暂无数据</div>
        {% endif %}
    </div>

    <!-- 办事处销售排名 -->
    <div class="section">
        <div class="section-title">🏆 办事处销售排名 Top 10</div>
        {% if office_ranking %}
        <ul class="ranking-list">
            {% for item in office_ranking %}
            <li class="ranking-item">
                <span class="rank">{{ item.rank }}</span>
                <span class="office">{{ item.office }}</span>
                <span class="amount">{{ item.amount }}</span>
            </li>
            {% endfor %}
        </ul>
        {% else %}
        <div class="no-data">暂无数据</div>
        {% endif %}
    </div>
</body>
</html>
"""

    def generate_all_reports(self, report_type='daily'):
        """
        生成所有报表
        Args:
            report_type: 报表类型（daily/weekly/monthly）
        Returns:
            dict: 报表文件路径
        """
        print("=" * 50)
        print(f"开始生成{report_type}报表...")
        print("=" * 50)

        # 加载数据
        sales_df, delivery_df, kpi, alerts = self.load_latest_processed_data()

        if sales_df is None and delivery_df is None:
            print("未找到处理后的数据")
            return None

        # 生成Excel报表
        excel_path = self.generate_excel_report(sales_df, delivery_df, kpi, report_type)

        # 生成HTML看板
        html_path = self.generate_html_dashboard(sales_df, delivery_df, kpi, alerts, report_type)

        print("\n" + "=" * 50)
        print("报表生成完成")
        print("=" * 50)
        print(f"Excel报表: {excel_path}")
        print(f"HTML看板: {html_path}")

        return {
            'excel_path': excel_path,
            'html_path': html_path,
        }


def main():
    """主函数"""
    import sys

    # 获取报表类型参数
    report_type = sys.argv[1] if len(sys.argv) > 1 else 'daily'

    generator = ReportGenerator()
    result = generator.generate_all_reports(report_type)

    if result:
        print("\n报表已生成，可以在浏览器中打开HTML文件查看")


if __name__ == "__main__":
    main()