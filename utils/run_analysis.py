# run_analysis.py
# !/usr/bin/env python
"""
SARS-CoV-2 Spike蛋白免疫逃逸分析系统
输入：PDB文件
输出：详细的风险评估报告
"""

import sys
import os
import yaml
import argparse
from pathlib import Path
import json
from typing import Dict

# 添加当前目录到路径
sys.path.append(str(Path(__file__).parent))

from utils.pdb_processor import SpikePDBProcessor
from utils.feature_extractor import SpikeFeatureExtractor
from utils.risk_predictor import ImmuneEscapeRiskPredictor
from utils.report_generator import ReportGenerator


# 在load_config函数中修改
def load_config(config_file: str = "config.yaml") -> Dict:
    config_path = os.path.join(os.path.dirname(__file__), config_file)
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def analyze_spike_pdb(pdb_file: str, output_dir: str = "./results") -> Dict:
    """
    分析Spike蛋白PDB文件

    参数:
        pdb_file: PDB文件路径
        output_dir: 输出目录

    返回:
        完整分析结果
    """
    print("=" * 70)
    print("🧬 SARS-CoV-2 Spike蛋白免疫逃逸分析系统")
    print("=" * 70)

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 加载配置
    config = load_config()

    # 步骤1: 解析PDB文件
    print("\n📁 步骤1: 解析PDB文件")
    print("-" * 40)

    pdb_processor = SpikePDBProcessor(pdb_file)
    if not pdb_processor.parse_pdb():
        print("❌ PDB文件解析失败")
        return None

    # 步骤2: 提取特征
    print("\n🔬 步骤2: 提取生物物理特征")
    print("-" * 40)

    feature_extractor = SpikeFeatureExtractor(config)
    features = feature_extractor.extract_all_features(pdb_processor)

    # 保存特征
    features_file = os.path.join(output_dir, "features.json")
    with open(features_file, 'w') as f:
        json.dump(features, f, indent=2, default=str)
    print(f"✅ 特征已保存到: {features_file}")

    # 步骤3: 风险评估
    print("\n⚠️  步骤3: 免疫逃逸风险评估")
    print("-" * 40)

    risk_predictor = ImmuneEscapeRiskPredictor(config)
    risk_assessment = risk_predictor.assess_risk(features)

    # 保存风险评估
    risk_file = os.path.join(output_dir, "risk_assessment.json")
    with open(risk_file, 'w') as f:
        json.dump(risk_assessment, f, indent=2, default=str)
    print(f"✅ 风险评估已保存到: {risk_file}")

    # 步骤4: 生成报告
    print("\n📋 步骤4: 生成分析报告")
    print("-" * 40)

    report_generator = ReportGenerator(config)
    report_file = report_generator.generate_full_report(
        pdb_file, features, risk_assessment, output_dir
    )

    # 整合结果
    results = {
        'pdb_file': pdb_file,
        'features': features,
        'risk_assessment': risk_assessment,
        'report_file': report_file,
        'output_dir': output_dir
    }

    # 显示简要结果
    print("\n" + "=" * 70)
    print("✅ 分析完成！")
    print("=" * 70)
    print(f"\n📊 简要结果:")
    print(f"  风险等级: {risk_assessment['risk_level']}")
    print(f"  风险分数: {risk_assessment['total_risk_score']:.2%}")
    print(f"  关键发现: {len(risk_assessment.get('key_findings', []))}条")
    print(f"  报告文件: {report_file}")
    print("\n" + "=" * 70)

    return results


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="SARS-CoV-2 Spike蛋白免疫逃逸分析系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run_analysis.py --pdb spike_structure.pdb
  python run_analysis.py --pdb spike.pdb --output ./my_results
        """
    )

    parser.add_argument(
        "--pdb",
        required=True,
        help="Spike蛋白PDB文件路径"
    )

    parser.add_argument(
        "--output",
        default="./results",
        help="输出目录 (默认: ./results)"
    )

    parser.add_argument(
        "--config",
        default="config.yaml",
        help="配置文件路径 (默认: config.yaml)"
    )

    args = parser.parse_args()

    # 检查文件是否存在
    if not os.path.exists(args.pdb):
        print(f"❌ 错误: PDB文件不存在 - {args.pdb}")
        return 1

    if not os.path.exists(args.config):
        print(f"⚠️  警告: 配置文件不存在，使用默认配置")

    try:
        # 运行分析
        results = analyze_spike_pdb(args.pdb, args.output)

        if results:
            return 0
        else:
            return 1

    except Exception as e:
        print(f"❌ 分析过程中发生错误: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())