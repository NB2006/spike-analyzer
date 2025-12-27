# report_generator.py
"""
生成详细的HTML和文本报告
"""

import json
from datetime import datetime
from typing import Dict
import os


class ReportGenerator:
    """分析报告生成器"""

    def __init__(self, config: Dict):
        self.config = config

    def generate_full_report(self, pdb_file: str, features: Dict,
                             risk_assessment: Dict, output_dir: str) -> str:
        """生成完整报告"""
        print("📋 生成分析报告...")

        # 创建HTML报告
        html_report = self._generate_html_report(pdb_file, features, risk_assessment)

        # 创建文本摘要
        text_summary = self._generate_text_summary(pdb_file, features, risk_assessment)

        # 保存文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_file = os.path.join(output_dir, f"report_{timestamp}.html")
        summary_file = os.path.join(output_dir, f"summary_{timestamp}.txt")

        # 使用utf-8编码写入文件
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_report)

        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(text_summary)

        print(f"✅ 报告已生成:")
        print(f"   HTML报告: {html_file}")
        print(f"   文本摘要: {summary_file}")

        return html_file

    def _generate_html_report(self, pdb_file: str, features: Dict,
                                  risk_assessment: Dict) -> str:
            """生成HTML报告"""
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 风险等级颜色
            risk_colors = {
                "高风险": "#dc3545",
                "中风险": "#ffc107",
                "低风险": "#28a745"
            }

            risk_level = risk_assessment.get('risk_level', '低风险')
            risk_color = risk_colors.get(risk_level, '#6c757d')

            # 获取特征数据
            rbd_features = features.get('rbd', {})
            mutation_features = features.get('mutation_impact', {})

            # 构建HTML - 使用f-string避免格式化问题
            html = f'''<!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>SARS-CoV-2 Spike免疫逃逸风险分析报告</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            .header {{ text-align: center; padding: 20px; background: #f8f9fa; }}
            .risk-level {{ font-size: 24px; font-weight: bold; padding: 10px; }}
            .section {{ margin: 30px 0; padding: 20px; border: 1px solid #dee2e6; }}
            .finding {{ padding: 10px; margin: 5px 0; background: #e9ecef; }}
            .metric {{ display: inline-block; margin: 10px; padding: 10px; }}
            .progress-bar {{ width: 100%; height: 20px; background: #e9ecef; }}
            .progress {{ height: 100%; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🧬 SARS-CoV-2 Spike蛋白免疫逃逸风险分析报告</h1>
            <p>分析时间: {timestamp} | PDB文件: {os.path.basename(pdb_file)}</p>
        </div>

        <div class="section">
            <h2>📊 总体风险评估</h2>
            <div class="risk-level" style="color: {risk_color};">
                {risk_level}
            </div>
            <p>风险分数: {risk_assessment.get('total_risk_score', 0):.2%}</p>

            <div class="progress-bar">
                <div class="progress" style="width: {risk_assessment.get('total_risk_score', 0) * 100}%; background: {risk_color};"></div>
            </div>
        </div>
    '''

            # 添加风险分解部分
            html += '''<div class="section">
            <h2>🔍 风险分解</h2>
            <div style="display: flex; flex-wrap: wrap;">
    '''

            breakdown = risk_assessment.get('risk_breakdown', {})
            for category, score in breakdown.items():
                percentage = score * 100
                category_name = category.replace('_', ' ').title()
                html += f'''<div class="metric">
                    <strong>{category_name}</strong><br>
                    {score:.2%}<br>
                    <div class="progress-bar" style="width: 100px;">
                        <div class="progress" style="width: {percentage}%; background: #007bff;"></div>
                    </div>
                </div>
    '''

            html += '''</div>
        </div>

        <div class="section">
            <h2>🧪 关键发现</h2>
    '''

            # 添加关键发现
            key_findings = risk_assessment.get('key_findings', [])
            if key_findings:
                for finding in key_findings:
                    html += f'<div class="finding">🔍 {finding}</div>\n'
            else:
                html += '<div class="finding">未发现显著风险因素</div>\n'

            # 添加详细特征
            html += f'''</div>

        <div class="section">
            <h2>📈 详细特征分析</h2>
            <h3>RBD区域特征</h3>
            <p>残基数量: {rbd_features.get('num_residues', 0)}</p>
            <p>平均疏水性: {rbd_features.get('avg_hydrophobicity', 0):.2f}</p>

            <h3>突变分析</h3>
            <p>总突变数: {mutation_features.get('total_mutations', 0)}</p>
            <p>关键突变数: {len(mutation_features.get('key_mutations', []))}</p>
        </div>

        <div class="section">
            <h2>📝 分析说明</h2>
            <p>本分析基于以下生物学原理:</p>
            <ul>
                <li>结构稳定性（盐桥、氢键、紧密程度）</li>
                <li>抗体结合界面特性</li>
                <li>ACE2结合亲和力变化</li>
                <li>进化压力下的突变模式</li>
            </ul>
            <p><em>注意：本分析为计算预测结果，仅供参考。实际风险评估需要实验验证。</em></p>
        </div>
    </body>
    </html>'''

            return html

    def _generate_text_summary(self, pdb_file: str, features: Dict,
                               risk_assessment: Dict) -> str:
        """生成文本摘要"""
        summary = []
        summary.append("=" * 70)
        summary.append("SARS-CoV-2 Spike蛋白免疫逃逸风险分析摘要")
        summary.append("=" * 70)
        summary.append(f"PDB文件: {os.path.basename(pdb_file)}")
        summary.append(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary.append("")

        # 总体风险评估
        summary.append("[总体风险评估]")
        summary.append(f"  风险等级: {risk_assessment.get('risk_level', '未知')}")
        summary.append(f"  风险分数: {risk_assessment.get('total_risk_score', 0):.2%}")
        summary.append("")

        # 风险分解
        summary.append("[风险分解]")
        breakdown = risk_assessment.get('risk_breakdown', {})
        for category, score in breakdown.items():
            summary.append(f"  {category.replace('_', ' ').title()}: {score:.2%}")
        summary.append("")

        # 关键发现
        summary.append("[关键发现]")
        key_findings = risk_assessment.get('key_findings', [])
        for i, finding in enumerate(key_findings, 1):
            summary.append(f"  {i}. {finding}")

        if not key_findings:
            summary.append("  未发现显著风险因素")
        summary.append("")

        # 特征摘要
        summary.append("[特征摘要]")

        # RBD特征
        rbd_features = features.get('rbd', {})
        summary.append(f"  RBD区域:")
        summary.append(f"    - 残基数: {rbd_features.get('num_residues', 0)}")
        summary.append(f"    - 平均疏水性: {rbd_features.get('avg_hydrophobicity', 0):.2f}")

        # 突变特征
        mutation_features = features.get('mutation_impact', {})
        summary.append(f"  突变分析:")
        summary.append(f"    - 总突变数: {mutation_features.get('total_mutations', 0)}")
        summary.append(f"    - 关键突变: {len(mutation_features.get('key_mutations', []))}")
        summary.append("")

        summary.append("=" * 70)
        summary.append("分析完成")
        summary.append("=" * 70)

        return "\n".join(summary)