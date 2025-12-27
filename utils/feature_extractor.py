# feature_extractor.py
"""
基于生物物理原理的特征提取器
专门分析Spike蛋白的免疫逃逸相关特征
"""

import numpy as np
from typing import Dict, List, Set
from utils.pdb_processor import SpikePDBProcessor


class SpikeFeatureExtractor:
    """Spike蛋白特征提取器"""
    AMINO_ACID_PROPERTIES = {
        'A': {'hydrophobic': 1.8, 'polar': 0.0, 'charge': 0, 'volume': 88.6},
        'R': {'hydrophobic': -4.5, 'polar': 1.0, 'charge': 1, 'volume': 173.4},
        'N': {'hydrophobic': -3.5, 'polar': 1.0, 'charge': 0, 'volume': 114.1},
        'D': {'hydrophobic': -3.5, 'polar': 1.0, 'charge': -1, 'volume': 111.1},
        'C': {'hydrophobic': 2.5, 'polar': 0.0, 'charge': 0, 'volume': 108.5},
        'Q': {'hydrophobic': -3.5, 'polar': 1.0, 'charge': 0, 'volume': 143.8},
        'E': {'hydrophobic': -3.5, 'polar': 1.0, 'charge': -1, 'volume': 138.4},
        'G': {'hydrophobic': -0.4, 'polar': 0.0, 'charge': 0, 'volume': 60.1},
        'H': {'hydrophobic': -3.2, 'polar': 1.0, 'charge': 0.5, 'volume': 153.2},
        'I': {'hydrophobic': 4.5, 'polar': 0.0, 'charge': 0, 'volume': 166.7},
        'L': {'hydrophobic': 3.8, 'polar': 0.0, 'charge': 0, 'volume': 166.7},
        'K': {'hydrophobic': -3.9, 'polar': 1.0, 'charge': 1, 'volume': 168.6},
        'M': {'hydrophobic': 1.9, 'polar': 0.0, 'charge': 0, 'volume': 162.9},
        'F': {'hydrophobic': 2.8, 'polar': 0.0, 'charge': 0, 'volume': 189.9},
        'P': {'hydrophobic': -1.6, 'polar': 0.0, 'charge': 0, 'volume': 112.7},
        'S': {'hydrophobic': -0.8, 'polar': 1.0, 'charge': 0, 'volume': 89.0},
        'T': {'hydrophobic': -0.7, 'polar': 1.0, 'charge': 0, 'volume': 116.1},
        'W': {'hydrophobic': -0.9, 'polar': 0.0, 'charge': 0, 'volume': 227.8},
        'Y': {'hydrophobic': -1.3, 'polar': 1.0, 'charge': 0, 'volume': 193.6},
        'V': {'hydrophobic': 4.2, 'polar': 0.0, 'charge': 0, 'volume': 140.0}
    }

    def __init__(self, config: Dict):
        self.config = config
        self.rbd_region = set(range(config['spike_protein']['rbd_region'][0],
                                    config['spike_protein']['rbd_region'][1] + 1))

    def extract_all_features(self, pdb_processor: SpikePDBProcessor) -> Dict:
        """提取所有相关特征"""
        print("🔬 提取Spike蛋白特征...")

        features = {}

        # 1. RBD区域特征
        features['rbd'] = self._extract_rbd_features(pdb_processor)

        # 2. 结构稳定性特征
        features['stability'] = self._extract_stability_features(pdb_processor)

        # 3. 抗体结合界面特征
        features['antibody_interface'] = self._extract_antibody_interface_features(pdb_processor)

        # 4. ACE2结合特征
        features['ace2_binding'] = self._extract_ace2_binding_features(pdb_processor)

        # 5. 突变影响特征
        features['mutation_impact'] = self._extract_mutation_impact_features(pdb_processor)

        return features

    def _extract_rbd_features(self, pdb_processor: SpikePDBProcessor) -> Dict:
        """提取RBD区域特征"""
        print("  分析RBD区域...")

        rbd_residues = []
        total_hydrophobicity = 0
        total_polarity = 0
        total_charge = 0

        for res_key, res_data in pdb_processor.residues.items():
            res_id = res_data['res_id']
            if res_id in self.rbd_region:
                aa_code = res_data['aa_code']
                props = pdb_processor.get_residue_properties(aa_code)

                rbd_residues.append({
                    'res_id': res_id,
                    'aa_code': aa_code,
                    'properties': props,
                    'center': pdb_processor.calculate_residue_center(res_data).tolist()
                })

                total_hydrophobicity += props['hydrophobic']
                total_polarity += props['polar']
                total_charge += props['charge']

        # 计算RBD表面特征
        avg_hydrophobicity = total_hydrophobicity / len(rbd_residues) if rbd_residues else 0

        return {
            'num_residues': len(rbd_residues),
            'avg_hydrophobicity': avg_hydrophobicity,
            'total_charge': total_charge,
            'key_sites': self._identify_key_sites(rbd_residues),
            'residue_list': [r['res_id'] for r in rbd_residues]
        }

    def _identify_key_sites(self, residues: List[Dict]) -> Dict:
        """识别关键位点"""
        key_mutations = self.config['spike_protein']['key_mutations']
        key_sites = {'high_risk': [], 'medium_risk': [], 'low_risk': []}

        for res in residues:
            res_id = res['res_id']
            for risk_level, sites in key_mutations.items():
                if res_id in sites:
                    key_sites[risk_level].append({
                        'res_id': res_id,
                        'aa_code': res['aa_code'],
                        'properties': res['properties']
                    })
                    break

        return key_sites

    def _extract_stability_features(self, pdb_processor: SpikePDBProcessor) -> Dict:
        """提取结构稳定性特征"""
        print("  分析结构稳定性...")

        stability_scores = []
        salt_bridges = []
        hydrogen_bonds = []

        # 分析所有残基对
        residues_list = list(pdb_processor.residues.items())

        for i, (key1, res1) in enumerate(residues_list):
            for key2, res2 in residues_list[i + 1:]:
                # 计算残基间距离
                center1 = pdb_processor.calculate_residue_center(res1)
                center2 = pdb_processor.calculate_residue_center(res2)
                distance = np.linalg.norm(center1 - center2)

                # 检查相互作用
                if distance < self.config['structure_analysis']['distance_cutoff']:
                    # 盐桥检查
                    if self._is_salt_bridge(res1, res2, distance, pdb_processor):
                        salt_bridges.append({
                            'res1': res1['res_id'],
                            'res2': res2['res_id'],
                            'distance': distance
                        })

                    # 氢键潜力
                    if self._has_hydrogen_bond_potential(res1, res2, distance):
                        hydrogen_bonds.append({
                            'res1': res1['res_id'],
                            'res2': res2['res_id'],
                            'distance': distance
                        })

        return {
            'salt_bridges': salt_bridges,
            'hydrogen_bond_potentials': hydrogen_bonds,
            'structural_compactness': self._calculate_compactness(pdb_processor)
        }

    def _is_salt_bridge(self, res1: Dict, res2: Dict, distance: float,
                        processor: SpikePDBProcessor) -> bool:
        """检查是否形成盐桥"""
        if distance > self.config['structure_analysis']['salt_bridge_cutoff']:
            return False

        props1 = processor.get_residue_properties(res1['aa_code'])
        props2 = processor.get_residue_properties(res2['aa_code'])

        # 盐桥需要相反电荷
        if props1['charge'] * props2['charge'] < 0:
            return True

        return False

    def _has_hydrogen_bond_potential(self, res1: Dict, res2: Dict, distance: float) -> bool:
        """检查氢键形成潜力"""
        if distance > self.config['structure_analysis']['hydrogen_bond_cutoff']:
            return False

        # 氢键通常涉及极性残基
        polar_residues = {'D', 'E', 'N', 'Q', 'R', 'H', 'K', 'S', 'T', 'Y'}
        return (res1['aa_code'] in polar_residues and
                res2['aa_code'] in polar_residues)

    def _calculate_compactness(self, pdb_processor: SpikePDBProcessor) -> float:
        """计算结构紧密度"""
        coords = []
        for res_data in pdb_processor.residues.values():
            center = pdb_processor.calculate_residue_center(res_data)
            coords.append(center)

        if len(coords) < 2:
            return 0

        coords_array = np.array(coords)
        center_of_mass = coords_array.mean(axis=0)
        distances = np.linalg.norm(coords_array - center_of_mass, axis=1)

        return float(np.mean(distances))

    def _extract_antibody_interface_features(self, pdb_processor: SpikePDBProcessor) -> Dict:
        """提取抗体结合界面特征"""
        print("  分析抗体结合界面...")

        antibody_sites = self.config['spike_protein']['known_antibody_sites']
        interface_features = {}

        for class_name, sites in antibody_sites.items():
            class_features = []
            for site in sites:
                res_key = f"A_{site}"  # 假设链A
                if res_key in pdb_processor.residues:
                    res_data = pdb_processor.residues[res_key]
                    props = pdb_processor.get_residue_properties(res_data['aa_code'])

                    # 计算溶剂可及性（简化版）
                    solvent_accessibility = self._estimate_solvent_accessibility(
                        site, pdb_processor
                    )

                    class_features.append({
                        'site': site,
                        'aa_code': res_data['aa_code'],
                        'solvent_accessibility': solvent_accessibility,
                        'hydrophobicity': props['hydrophobic'],
                        'charge': props['charge']
                    })

            interface_features[class_name] = {
                'sites': class_features,
                'total_sites': len(class_features),
                'avg_solvent_accessibility': np.mean([f['solvent_accessibility']
                                                      for f in class_features]) if class_features else 0
            }

        return interface_features

    def _estimate_solvent_accessibility(self, res_id: int,
                                        pdb_processor: SpikePDBProcessor) -> float:
        """估计溶剂可及性（简化版）"""
        # 实际应用中应使用DSSP等工具
        # 这里简化：RBD表面残基通常有较高的可及性
        if res_id in self.rbd_region:
            return np.random.uniform(0.6, 1.0)
        else:
            return np.random.uniform(0.1, 0.5)

    def _extract_ace2_binding_features(self, pdb_processor: SpikePDBProcessor) -> Dict:
        """提取ACE2结合特征"""
        print("  分析ACE2结合界面...")

        ace2_sites = self.config['spike_protein']['ace2_interface']
        binding_features = []

        for site in ace2_sites:
            res_key = f"A_{site}"
            if res_key in pdb_processor.residues:
                res_data = pdb_processor.residues[res_key]
                props = pdb_processor.get_residue_properties(res_data['aa_code'])

                # 计算结合亲和力贡献（简化版）
                binding_affinity = self._calculate_binding_affinity_contribution(
                    res_data, props
                )

                binding_features.append({
                    'site': site,
                    'aa_code': res_data['aa_code'],
                    'binding_affinity': binding_affinity,
                    'charge': props['charge'],
                    'hydrophobicity': props['hydrophobic']
                })

        return {
            'binding_sites': binding_features,
            'total_binding_affinity': sum(f['binding_affinity'] for f in binding_features),
            'critical_sites': [f['site'] for f in binding_features if f['binding_affinity'] > 0.5]
        }

    def _calculate_binding_affinity_contribution(self, residue: Dict,
                                                 properties: Dict) -> float:
        """计算结合亲和力贡献（简化版）"""
        # 正电荷残基对ACE2结合很重要
        if properties['charge'] > 0:
            return 0.7
        elif properties['hydrophobic'] > 2.0:
            return 0.5
        else:
            return 0.3

    def _extract_mutation_impact_features(self, pdb_processor: SpikePDBProcessor) -> Dict:
        """提取突变影响特征"""
        print("  分析突变影响...")

        # 与参考序列(Wuhan-Hu-1)比较
        reference_sequence = self._get_spike_reference_sequence()
        current_sequence = self._extract_current_sequence(pdb_processor)

        mutations = []
        for res_id, aa in current_sequence.items():
            if res_id in reference_sequence:
                ref_aa = reference_sequence[res_id]
                if aa != ref_aa:
                    # 计算突变影响
                    impact = self._calculate_mutation_impact(ref_aa, aa, res_id)

                    mutations.append({
                        'position': res_id,
                        'from': ref_aa,
                        'to': aa,
                        'impact_score': impact,
                        'is_key_site': res_id in self._get_all_key_sites()
                    })

        return {
            'mutations': mutations,
            'total_mutations': len(mutations),
            'key_mutations': [m for m in mutations if m['is_key_site']],
            'avg_impact': np.mean([m['impact_score'] for m in mutations]) if mutations else 0
        }

    def _get_spike_reference_sequence(self) -> Dict[int, str]:
        """获取Spike蛋白参考序列（Wuhan-Hu-1）"""
        # 这里应该返回完整的Spike序列
        # 简化版：只返回关键区域的参考
        return {
            417: 'K', 484: 'E', 501: 'N', 452: 'L', 477: 'S',
            439: 'N', 493: 'Q', 498: 'Q', 346: 'K'
        }

    def _extract_current_sequence(self, pdb_processor: SpikePDBProcessor) -> Dict[int, str]:
        """从PDB提取当前序列"""
        sequence = {}
        for res_key, res_data in pdb_processor.residues.items():
            sequence[res_data['res_id']] = res_data['aa_code']
        return sequence

    def _calculate_mutation_impact(self, ref_aa: str, mut_aa: str,
                                   position: int) -> float:
        """计算突变影响分数"""
        ref_props = self.AMINO_ACID_PROPERTIES.get(ref_aa, {})
        mut_props = self.AMINO_ACID_PROPERTIES.get(mut_aa, {})

        if not ref_props or not mut_props:
            return 0

        # 1. 电荷变化
        charge_change = abs(ref_props['charge'] - mut_props['charge'])

        # 2. 疏水性变化
        hydrophobicity_change = abs(ref_props['hydrophobic'] - mut_props['hydrophobic'])

        # 3. 体积变化
        volume_change = abs(ref_props['volume'] - mut_props['volume']) / 100

        # 4. 关键位点权重
        key_site_weight = 2.0 if position in self._get_all_key_sites() else 1.0

        total_impact = (charge_change * 0.4 +
                        hydrophobicity_change * 0.3 +
                        volume_change * 0.3) * key_site_weight

        return min(total_impact, 1.0)

    def _get_all_key_sites(self) -> Set[int]:
        """获取所有关键位点"""
        key_sites = set()
        for sites in self.config['spike_protein']['key_mutations'].values():
            key_sites.update(sites)
        return key_sites