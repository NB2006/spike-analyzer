# batch_analyze.py
import os
import sys
import glob
import json
from pathlib import Path

# 添加当前目录到路径
sys.path.append(str(Path(__file__).parent))

from utils.run_analysis import analyze_spike_pdb


def batch_analyze_pdb_files(pdb_dir, output_base_dir="./batch_results"):
    """
    批量分析PDB文件

    参数:
        pdb_dir: PDB文件目录
        output_base_dir: 输出基础目录
    """

    # 创建输出目录
    os.makedirs(output_base_dir, exist_ok=True)

    # 获取所有PDB文件
    pdb_files = glob.glob(os.path.join(pdb_dir, "*.pdb"))

    if not pdb_files:
        print(f"❌ 在目录 {pdb_dir} 中没有找到PDB文件")
        return []

    print(f"🔍 找到 {len(pdb_files)} 个PDB文件")

    results_summary = []

    for i, pdb_path in enumerate(pdb_files, 1):
        pdb_name = os.path.basename(pdb_path)
        print(f"\n{'=' * 70}")
        print(f"📊 [{i}/{len(pdb_files)}] 分析: {pdb_name}")
        print('=' * 70)

        # 为每个文件创建独立的输出目录
        output_dir = os.path.join(output_base_dir, pdb_name.replace('.pdb', ''))
        os.makedirs(output_dir, exist_ok=True)

        try:
            # 调用现有的分析函数
            results = analyze_spike_pdb(pdb_path, output_dir)

            if results:
                risk = results['risk_assessment']
                result_item = {
                    'file': pdb_name,
                    'path': pdb_path,
                    'risk_level': risk['risk_level'],
                    'risk_score': float(risk['total_risk_score']),
                    'risk_breakdown': risk['risk_breakdown'],
                    'report_file': results['report_file'],
                    'output_dir': output_dir,
                    'status': 'success'
                }

                # 添加关键发现
                if 'key_findings' in risk:
                    result_item['key_findings'] = risk['key_findings']

                results_summary.append(result_item)

                print(f"✅ 完成: {risk['risk_level']} ({risk['total_risk_score']:.2%})")
                print(f"📁 报告: {os.path.basename(results['report_file'])}")

            else:
                results_summary.append({
                    'file': pdb_name,
                    'path': pdb_path,
                    'status': 'failed',
                    'error': '分析失败'
                })
                print("❌ 分析失败")

        except Exception as e:
            error_msg = str(e)
            results_summary.append({
                'file': pdb_name,
                'path': pdb_path,
                'status': 'error',
                'error': error_msg
            })
            print(f"❌ 错误: {error_msg}")

    # 生成汇总报告
    print(f"\n{'=' * 70}")
    print("📊 批量分析汇总报告")
    print('=' * 70)

    # 按风险分数排序
    successful_results = [r for r in results_summary if r['status'] == 'success']
    successful_results.sort(key=lambda x: x['risk_score'], reverse=True)

    print("\n📈 按风险排序:")
    print("-" * 70)
    print(f"{'序号':<4} {'文件名':<25} {'风险等级':<8} {'风险分数':<10} {'关键发现'}")
    print("-" * 70)

    for i, result in enumerate(successful_results, 1):
        key_findings_count = len(result.get('key_findings', []))
        print(
            f"{i:<4} {result['file']:<25} {result['risk_level']:<8} {result['risk_score']:<10.2%} {key_findings_count}条")

    # 统计信息
    total = len(results_summary)
    success = len([r for r in results_summary if r['status'] == 'success'])
    failed = len([r for r in results_summary if r['status'] == 'failed'])
    errors = len([r for r in results_summary if r['status'] == 'error'])

    print(f"\n📊 统计信息:")
    print(f"  总计: {total}个文件")
    print(f"  成功: {success}个")
    print(f"  失败: {failed}个")
    print(f"  错误: {errors}个")

    # 保存汇总结果
    summary_file = os.path.join(output_base_dir, "batch_summary.json")
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(results_summary, f, indent=2, ensure_ascii=False, default=str)

    print(f"\n✅ 批量分析完成！")
    print(f"📁 汇总结果: {summary_file}")
    print(f"📁 详细报告在各文件的独立目录中")

    return results_summary


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="批量分析PDB文件")
    parser.add_argument("--dir", required=True, help="PDB文件目录路径")
    parser.add_argument("--output", default="./batch_results", help="输出目录")

    args = parser.parse_args()

    batch_analyze_pdb_files(args.dir, args.output)