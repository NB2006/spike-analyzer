# risk_predictor.py
"""
基于生物物理特征的风险评估器
不使用机器学习黑盒，基于明确的生物学规则
"""

import numpy as np
from typing import Dict, List


class ImmuneEscapeRiskPredictor:
    """免疫逃逸风险评估器"""

    def __init__(self, config: Dict):
        self.config = config
        self.weights = config['risk_assessment']['weights']

    def assess_risk(self, features: Dict) -> Dict:
        """综合评估免疫逃逸风险"""
        print("⚠️  评估免疫逃逸风险...")

        # 1. 结构去稳定性风险
        stability_risk = self._calculate_stability_risk(features['stability'])

        # 2. 抗体结合界面影响
        antibody_risk = self._calculate_antibody_risk(features['antibody_interface'])

        # 3. ACE2亲和力变化风险
        ace2_risk = self._calculate_ace2_risk(features['ace2_binding'])

        # 4. 进化压力风险
        evolutionary_risk = self._calculate_evolutionary_risk(features['mutation_impact'])

        # 5. 综合风险分数
        total_risk = (
                stability_risk * self.weights['structural_destabilization'] +
                antibody_risk * self.weights['antibody_interface_impact'] +
                ace2_risk * self.weights['ace2_affinity_change'] +
                evolutionary_risk * self.weights['evolutionary_pressure']
        )

        # 6. 风险等级
        risk_level = self._determine_risk_level(total_risk)

        return {
            'total_risk_score': float(total_risk),
            'risk_level': risk_level,
            'risk_breakdown': {
                'structural_destabilization': float(stability_risk),
                'antibody_interface_impact': float(antibody_risk),
                'ace2_affinity_change': float(ace2_risk),
                'evolutionary_pressure': float(evolutionary_risk)
            },
            'key_findings': self._generate_key_findings(features, total_risk)
        }

    def _calculate_stability_risk(self, stability_features: Dict) -> float:
        """计算结构去稳定性风险"""
        # 盐桥数量减少增加风险
        salt_bridges = len(stability_features.get('salt_bridges', []))

        # 氢键潜力减少增加风险
        h_bonds = len(stability_features.get('hydrogen_bond_potentials', []))

        # 结构紧密度降低增加风险
        compactness = stability_features.get('structural_compactness', 0)

        # 归一化风险计算
        salt_bridge_risk = max(0, 1 - salt_bridges / 20)  # 假设20个盐桥是正常的
        h_bond_risk = max(0, 1 - h_bonds / 50)  # 假设50个氢键是正常的
        compactness_risk = min(1, compactness / 40)  # 假设40Å是合理的回转半径

        return (salt_bridge_risk * 0.3 + h_bond_risk * 0.4 + compactness_risk * 0.3)

    def _calculate_antibody_risk(self, antibody_features: Dict) -> float:
        """计算抗体结合界面风险"""
        total_risk = 0

        for class_name, class_features in antibody_features.items():
            if isinstance(class_features, dict):
                sites = class_features.get('sites', [])
                for site in sites:
                    # 突变导致疏水性降低或电荷改变会增加风险
                    hydrophobicity = site.get('hydrophobicity', 0)
                    charge = site.get('charge', 0)

                    site_risk = 0
                    if hydrophobicity < -2:  # 极性残基
                        site_risk += 0.3
                    if abs(charge) > 0:  # 带电残基
                        site_risk += 0.4

                    total_risk += site_risk * 0.1  # 加权平均

        return min(total_risk, 1.0)

    def _calculate_ace2_risk(self, ace2_features: Dict) -> float:
        """计算ACE2亲和力变化风险"""
        binding_affinity = ace2_features.get('total_binding_affinity', 0)
        critical_sites = ace2_features.get('critical_sites', [])

        # 结合亲和力增加可能导致更强的感染性
        affinity_risk = min(1, binding_affinity / 5)  # 归一化

        # 关键位点突变数量
        mutation_risk = len(critical_sites) * 0.1

        return min(affinity_risk + mutation_risk, 1.0)

    def _calculate_evolutionary_risk(self, mutation_features: Dict) -> float:
        """计算进化压力风险"""
        mutations = mutation_features.get('mutations', [])
        key_mutations = mutation_features.get('key_mutations', [])
        avg_impact = mutation_features.get('avg_impact', 0)

        # 总突变数量风险
        mutation_count_risk = min(1, len(mutations) / 10)

        # 关键突变风险
        key_mutation_risk = min(1, len(key_mutations) / 3)

        # 平均影响风险
        impact_risk = avg_impact

        return (mutation_count_risk * 0.2 +
                key_mutation_risk * 0.5 +
                impact_risk * 0.3)

    def _determine_risk_level(self, risk_score: float) -> str:
        """确定风险等级"""
        thresholds = self.config['risk_assessment']['thresholds']

        if risk_score >= thresholds['high_risk']:
            return "高风险"
        elif risk_score >= thresholds['medium_risk']:
            return "中风险"
        else:
            return "低风险"

    def _generate_key_findings(self, features: Dict, total_risk: float) -> List[str]:
        """生成关键发现"""
        findings = []

        # RBD特征
        rbd_features = features.get('rbd', {})
        if rbd_features.get('total_charge', 0) < -5:
            findings.append("RBD区域净负电荷，可能影响抗体结合")

        # 突变影响
        mutation_features = features.get('mutation_impact', {})
        key_mutations = mutation_features.get('key_mutations', [])
        if len(key_mutations) >= 2:
            findings.append(f"发现{len(key_mutations)}个关键位点突变")

        # 结构稳定性
        stability_features = features.get('stability', {})
        if len(stability_features.get('salt_bridges', [])) < 5:
            findings.append("盐桥数量较少，结构稳定性可能降低")

        return findings