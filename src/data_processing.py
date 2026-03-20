"""
数据处理模块
负责读取、清洗、处理销售数据和提货进度数据
"""

import pandas as pd
import os
import glob
from datetime import datetime
import config


class DataProcessor:
    """数据处理器"""

    def __init__(self):
        self.raw_data_dir = config.PATH_CONFIG["raw_data_dir"]
        self.processed_data_dir = config.PATH_CONFIG["processed_data_dir"]
        self.column_mapping = config.COLUMN_MAPPING

    def find_latest_file(self, pattern):
        """
        查找最新的数据文件
        Args:
            pattern: 文件名模式（支持通配符）
        Returns:
            最新文件的路径
        """
        # 使用更灵活的匹配方式
        all_files = glob.glob(os.path.join(self.raw_data_dir, "*"))

        # 提取关键词进行匹配
        keywords = pattern.replace("*", "").split(".")[0]  # 去掉扩展名部分
        files = [f for f in all_files if keywords in os.path.basename(f)]

        if not files:
            return None
        # 按修改时间排序，返回最新的文件
        files.sort(key=os.path.getmtime, reverse=True)
        return files[0]

    def load_sales_detail(self):
        """
        加载销售明细表
        Returns:
            DataFrame: 销售数据
        """
        file_path = self.find_latest_file(config.FILE_PATTERNS["sales_detail"])
        if not file_path:
            print("未找到销售明细表文件")
            return None

        print(f"加载销售明细表: {file_path}")

        # 根据文件扩展名选择读取方式
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        else:
            df = pd.read_excel(file_path)

        # 列名映射
        mapping = self.column_mapping["sales_detail"]
        df = df.rename(columns={v: k for k, v in mapping.items() if v in df.columns})

        # 数据类型转换
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        if 'amount' in df.columns:
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        if 'quantity' in df.columns:
            df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')

        # 添加年月字段
        if 'date' in df.columns:
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['year_month'] = df['date'].dt.strftime('%Y-%m')

        return df

    def load_delivery_progress(self):
        """
        加载提货进度表
        Returns:
            DataFrame: 提货进度数据
        """
        file_path = self.find_latest_file(config.FILE_PATTERNS["delivery_progress"])
        if not file_path:
            print("未找到提货进度表文件")
            return None

        print(f"加载提货进度表: {file_path}")

        # 根据文件扩展名选择读取方式
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        else:
            df = pd.read_excel(file_path)

        # 列名映射
        mapping = self.column_mapping["delivery_progress"]
        df = df.rename(columns={v: k for k, v in mapping.items() if v in df.columns})

        # 数据类型转换
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        if 'target_quantity' in df.columns:
            df['target_quantity'] = pd.to_numeric(df['target_quantity'], errors='coerce')
        if 'actual_quantity' in df.columns:
            df['actual_quantity'] = pd.to_numeric(df['actual_quantity'], errors='coerce')
        if 'progress_rate' in df.columns:
            df['progress_rate'] = pd.to_numeric(df['progress_rate'], errors='coerce')

        # 计算完成率（如果未提供）
        if 'progress_rate' not in df.columns and 'target_quantity' in df.columns and 'actual_quantity' in df.columns:
            df['progress_rate'] = (df['actual_quantity'] / df['target_quantity'] * 100).round(2)

        # 添加年月字段
        if 'date' in df.columns:
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['year_month'] = df['date'].dt.strftime('%Y-%m')

        return df

    def calculate_kpi(self, sales_df, delivery_df):
        """
        计算KPI指标
        Args:
            sales_df: 销售数据
            delivery_df: 提货进度数据
        Returns:
            dict: KPI指标字典
        """
        kpi = {}

        # 销售总额（最近30天）
        if sales_df is not None and 'amount' in sales_df.columns:
            recent_sales = sales_df[sales_df['date'] >= datetime.now() - pd.Timedelta(days=30)]
            kpi['total_sales'] = recent_sales['amount'].sum() / 10000  # 转换为万元
            kpi['total_sales_unit'] = '万元'

        # 提货完成率
        if delivery_df is not None and 'progress_rate' in delivery_df.columns:
            kpi['avg_delivery_rate'] = delivery_df['progress_rate'].mean()
            kpi['avg_delivery_rate_unit'] = '%'

        # 区域销售排名
        if sales_df is not None and 'region' in sales_df.columns and 'amount' in sales_df.columns:
            region_sales = sales_df.groupby('region')['amount'].sum().sort_values(ascending=False)
            kpi['region_ranking'] = region_sales.to_dict()

        # 办事处销售排名
        if sales_df is not None and 'office' in sales_df.columns and 'amount' in sales_df.columns:
            office_sales = sales_df.groupby('office')['amount'].sum().sort_values(ascending=False)
            kpi['office_ranking'] = office_sales.head(10).to_dict()

        return kpi

    def check_alerts(self, delivery_df):
        """
        检查预警信息
        Args:
            delivery_df: 提货进度数据
        Returns:
            list: 预警信息列表
        """
        alerts = []

        if delivery_df is None:
            return alerts

        thresholds = config.ALERT_THRESHOLDS

        # 检查提货完成率预警
        if 'progress_rate' in delivery_df.columns:
            low_delivery = delivery_df[delivery_df['progress_rate'] < thresholds['delivery_rate_low']]
            if not low_delivery.empty:
                for _, row in low_delivery.iterrows():
                    alerts.append({
                        'type': '提货完成率低',
                        'level': 'warning',
                        'message': f"{row.get('region', '未知')} - {row.get('office', '未知')}: 完成率 {row['progress_rate']}%",
                        'value': row['progress_rate'],
                        'threshold': thresholds['delivery_rate_low'],
                    })

        return alerts

    def save_processed_data(self, sales_df, delivery_df, kpi, alerts):
        """
        保存处理后的数据
        Args:
            sales_df: 销售数据
            delivery_df: 提货进度数据
            kpi: KPI指标
            alerts: 预警信息
        """
        # 确保目录存在
        os.makedirs(self.processed_data_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # 保存销售数据
        if sales_df is not None:
            sales_path = os.path.join(self.processed_data_dir, f'sales_processed_{timestamp}.csv')
            sales_df.to_csv(sales_path, index=False, encoding='utf-8-sig')
            print(f"销售数据已保存: {sales_path}")

        # 保存提货进度数据
        if delivery_df is not None:
            delivery_path = os.path.join(self.processed_data_dir, f'delivery_processed_{timestamp}.csv')
            delivery_df.to_csv(delivery_path, index=False, encoding='utf-8-sig')
            print(f"提货进度数据已保存: {delivery_path}")

        # 保存KPI数据
        kpi_path = os.path.join(self.processed_data_dir, f'kpi_{timestamp}.json')
        import json
        with open(kpi_path, 'w', encoding='utf-8') as f:
            json.dump(kpi, f, ensure_ascii=False, indent=2)
        print(f"KPI数据已保存: {kpi_path}")

        # 保存预警信息
        if alerts:
            alerts_path = os.path.join(self.processed_data_dir, f'alerts_{timestamp}.json')
            with open(alerts_path, 'w', encoding='utf-8') as f:
                json.dump(alerts, f, ensure_ascii=False, indent=2)
            print(f"预警信息已保存: {alerts_path}")

        return {
            'sales_path': sales_path if sales_df is not None else None,
            'delivery_path': delivery_path if delivery_df is not None else None,
            'kpi_path': kpi_path,
            'alerts_path': alerts_path if alerts else None,
        }

    def process_all(self):
        """
        处理所有数据
        Returns:
            dict: 处理结果
        """
        print("=" * 50)
        print("开始处理数据...")
        print("=" * 50)

        # 加载数据
        sales_df = self.load_sales_detail()
        delivery_df = self.load_delivery_progress()

        if sales_df is None and delivery_df is None:
            print("未找到任何数据文件")
            return None

        # 计算KPI
        kpi = self.calculate_kpi(sales_df, delivery_df)

        # 检查预警
        alerts = self.check_alerts(delivery_df)

        # 保存数据
        result = self.save_processed_data(sales_df, delivery_df, kpi, alerts)

        # 打印摘要
        print("\n" + "=" * 50)
        print("数据处理完成")
        print("=" * 50)
        if sales_df is not None:
            print(f"销售数据: {len(sales_df)} 条记录")
        if delivery_df is not None:
            print(f"提货进度数据: {len(delivery_df)} 条记录")
        print(f"KPI指标: {len(kpi)} 项")
        print(f"预警信息: {len(alerts)} 条")

        return result


def main():
    """主函数"""
    processor = DataProcessor()
    result = processor.process_all()
    if result:
        print("\n处理结果:")
        for key, value in result.items():
            if value:
                print(f"  {key}: {value}")


if __name__ == "__main__":
    main()