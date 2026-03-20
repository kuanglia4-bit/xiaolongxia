"""
主程序
整合数据处理和报表生成，提供统一的命令行接口
"""

import sys
import os

# 将当前目录添加到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from data_processing import DataProcessor
from report_generator import ReportGenerator


def print_banner():
    """打印欢迎横幅"""
    print("=" * 60)
    print("  佛山职能平台管理工具")
    print("  珠江啤酒佛山地区销售绩效管理系统")
    print("=" * 60)
    print()


def print_usage():
    """打印使用说明"""
    print("使用方法:")
    print("  python main.py [命令] [参数]")
    print()
    print("命令:")
    print("  process          - 处理数据（销售明细表 + 提货进度表）")
    print("  report [type]    - 生成报表（daily/weekly/monthly，默认daily）")
    print("  all [type]       - 处理数据并生成报表（daily/weekly/monthly，默认daily）")
    print("  help             - 显示帮助信息")
    print()
    print("示例:")
    print("  python main.py process          # 只处理数据")
    print("  python main.py report daily     # 生成日报表")
    print("  python main.py all weekly       # 处理数据并生成周报表")
    print()


def process_data():
    """处理数据"""
    print_banner()
    print("开始处理数据...")
    processor = DataProcessor()
    result = processor.process_all()
    return result


def generate_report(report_type='daily'):
    """生成报表"""
    print_banner()
    print(f"开始生成{report_type}报表...")
    generator = ReportGenerator()
    result = generator.generate_all_reports(report_type)
    return result


def process_and_report(report_type='daily'):
    """处理数据并生成报表"""
    print_banner()
    print(f"开始处理数据并生成{report_type}报表...")
    print()

    # 处理数据
    print("步骤1: 处理数据")
    processor = DataProcessor()
    process_result = processor.process_all()

    if not process_result:
        print("数据处理失败，无法生成报表")
        return None

    print()

    # 生成报表
    print("步骤2: 生成报表")
    generator = ReportGenerator()
    report_result = generator.generate_all_reports(report_type)

    print()
    print("=" * 60)
    print("完成！")
    print("=" * 60)

    return {
        'process_result': process_result,
        'report_result': report_result,
    }


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print_usage()
        return

    command = sys.argv[1].lower()

    if command == 'help':
        print_usage()
    elif command == 'process':
        process_data()
    elif command == 'report':
        report_type = sys.argv[2] if len(sys.argv) > 2 else 'daily'
        generate_report(report_type)
    elif command == 'all':
        report_type = sys.argv[2] if len(sys.argv) > 2 else 'daily'
        process_and_report(report_type)
    else:
        print(f"未知命令: {command}")
        print_usage()


if __name__ == "__main__":
    main()