# pdb_processor.py
"""
专门针对SARS-CoV-2 Spike蛋白的PDB处理器
基于真实的生物物理原理，不使用深度学习黑盒
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import os


class SpikePDBProcessor:
    """SARS-CoV-2 Spike蛋白专用PDB处理器"""

    # 氨基酸特性表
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

    # 电荷相互作用对
    CHARGE_INTERACTIONS = {
        ('+', '-'): -1.0,  # 吸引力
        ('+', '+'): 0.5,  # 排斥力
        ('-', '-'): 0.5,  # 排斥力
        ('+', '0'): -0.2,  # 弱吸引力
        ('-', '0'): -0.2  # 弱吸引力
    }

    def __init__(self, pdb_file: str):
        self.pdb_file = pdb_file
        self.atoms = []
        self.residues = {}

    def parse_pdb(self) -> bool:
        """解析PDB文件，提取残基和原子信息"""
        print(f"📖 解析PDB文件: {os.path.basename(self.pdb_file)}")

        try:
            # 尝试多种编码方式
            encodings = ['utf-8', 'latin-1', 'cp1252']

            for encoding in encodings:
                try:
                    with open(self.pdb_file, 'r', encoding=encoding) as f:
                        lines = f.readlines()
                        break
                except UnicodeDecodeError:
                    continue
            else:
                # 如果所有编码都失败，使用二进制模式
                with open(self.pdb_file, 'rb') as f:
                    lines = [line.decode('utf-8', errors='ignore') for line in f]

            for line in lines:
                if line.startswith('ATOM'):
                    self._parse_atom_line(line)

            print(f"✅ 解析完成: {len(self.atoms)}个原子, {len(self.residues)}个残基")
            return True

        except Exception as e:
            print(f"❌ 解析失败: {str(e)}")
            return False

    def _parse_atom_line(self, line: str):
        """解析ATOM行"""
        try:
            atom_num = int(line[6:11].strip())
            atom_name = line[12:16].strip()
            res_name = line[17:20].strip()
            chain = line[21:22].strip()
            res_id = int(line[22:26].strip())
            x = float(line[30:38].strip())
            y = float(line[38:46].strip())
            z = float(line[46:54].strip())

            # 转换为单字母氨基酸代码
            aa_code = self._resname_to_aa(res_name)
            if aa_code:
                atom_info = {
                    'atom_num': atom_num,
                    'atom_name': atom_name,
                    'res_name': res_name,
                    'aa_code': aa_code,
                    'chain': chain,
                    'res_id': res_id,
                    'x': x, 'y': y, 'z': z
                }

                self.atoms.append(atom_info)

                # 记录残基信息
                res_key = f"{chain}_{res_id}"
                if res_key not in self.residues:
                    self.residues[res_key] = {
                        'chain': chain,
                        'res_id': res_id,
                        'aa_code': aa_code,
                        'res_name': res_name,
                        'atoms': [],
                        'coordinates': []
                    }

                self.residues[res_key]['atoms'].append(atom_name)
                self.residues[res_key]['coordinates'].append([x, y, z])

        except (ValueError, IndexError):
            pass

    def _resname_to_aa(self, resname: str) -> Optional[str]:
        """三字母氨基酸代码转单字母"""
        mapping = {
            'ALA': 'A', 'ARG': 'R', 'ASN': 'N', 'ASP': 'D',
            'CYS': 'C', 'GLU': 'E', 'GLN': 'Q', 'GLY': 'G',
            'HIS': 'H', 'ILE': 'I', 'LEU': 'L', 'LYS': 'K',
            'MET': 'M', 'PHE': 'F', 'PRO': 'P', 'SER': 'S',
            'THR': 'T', 'TRP': 'W', 'TYR': 'Y', 'VAL': 'V'
        }
        return mapping.get(resname, None)

    def calculate_residue_center(self, residue_data: Dict) -> np.ndarray:
        """计算残基的几何中心"""
        coords = np.array(residue_data['coordinates'])
        return coords.mean(axis=0) if len(coords) > 0 else np.array([0, 0, 0])

    def get_residue_properties(self, aa_code: str) -> Dict:
        """获取氨基酸的物理化学性质"""
        return self.AMINO_ACID_PROPERTIES.get(aa_code, {
            'hydrophobic': 0, 'polar': 0, 'charge': 0, 'volume': 100
        })