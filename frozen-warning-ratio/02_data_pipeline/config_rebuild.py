# -*- coding: utf-8 -*-
"""
统一数据重建管线 - 共享配置
=========================================
原则：确定性、无人工干预、逻辑与旧管线一致
- 阶段划分参数化：K ∈ STAGE_KS，K<=5 按原语义边界合并，K>5 按比例细分
- 标签规则（方案B）：grade < 60 → label=1（含 grade=0 的缺考/退学学生），否则 label=0
- grade 计算公式（已验证）：
    2020-2023: grade = MOOCgrade*0.4 + offlinegrade（周考均次排名+期末排名折算60分制）
    2024-2025: grade = 学校最终成绩单"总成绩"（sha256(姓名+学号)匹配SID）
"""
import os

# ==================== 路径 ====================
EDM_ROOT = r"D:\Develop\Workshop"
WN = os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "without_note")
REBUILD_DIR = os.path.join(EDM_ROOT, "10_datasets", "20_pipelines", "private_rebuild")
MASTER_DIR = os.path.join(REBUILD_DIR, "rebuilt_data", "master")
STAGES_ROOT = os.path.join(REBUILD_DIR, "rebuilt_data", "stages")
REPORT_DIR = os.path.join(REBUILD_DIR, "reports")
MANIFEST_PATH = os.path.join(REBUILD_DIR, "rebuilt_data", "manifest_partitions.json")

YEARS = [2020, 2021, 2022, 2023, 2024, 2025]

# 旧管线的updated最终数据（用于对照验证）
OLD_MERGED_DIR = os.path.join(WN, "Merged_20-25_完全完整60分_update为正确grade")

# ==================== 阶段划分 ====================
# 原6阶段体系中的5个内容阶段（第6阶段无内容）：
#   (视频起始,视频结束, 章节测验起始,章节测验结束, 作业起始,作业结束)
# 资源总量：37个任务点(视频) / 13个章节测验 / 10次作业
BASE_STAGES = [
    (0, 11, 0, 4, 0, 3),
    (11, 22, 4, 7, 3, 6),
    (22, 24, 7, 8, 6, 6),
    (24, 28, 8, 11, 6, 8),
    (28, 37, 11, 13, 8, 10),
]
N_VIDEO, N_CHAPTER, N_HOMEWORK = 37, 13, 10

STAGE_KS = [2, 3, 4, 5, 6, 7, 8]


def semantic_partition(K):
    """K<=5：将5个原语义阶段合并为K个连续组（尽量均衡，前面的组更大）。
    K=5 即原'6阶段'体系基线。"""
    assert 1 <= K <= 5
    sizes = [5 // K + (1 if i < 5 % K else 0) for i in range(K)]
    parts, idx = [], 0
    for s in sizes:
        grp = BASE_STAGES[idx:idx + s]
        parts.append((grp[0][0], grp[-1][1], grp[0][2], grp[-1][3], grp[0][4], grp[-1][5]))
        idx += s
    return parts


def _prop_bounds(n, K):
    """将n个资源按比例分为K个连续块，边界严格递增"""
    b = [round(i * n / K) for i in range(K + 1)]
    for i in range(1, K + 1):
        if b[i] <= b[i - 1]:
            b[i] = b[i - 1] + 1
    if b[-1] > n:  # 末尾越界时回压
        b[-1] = n
        for i in range(K - 1, 0, -1):
            if b[i] >= b[i + 1]:
                b[i] = b[i + 1] - 1
            if b[i] < b[i - 1]:
                b[i - 1] = b[i] - 1
    return b


def proportional_partition(K):
    """K>5：各资源独立按比例细分为K块（覆盖全部资源）"""
    vb = _prop_bounds(N_VIDEO, K)
    tb = _prop_bounds(N_CHAPTER, K)
    hb = _prop_bounds(N_HOMEWORK, K)
    return [(vb[i], vb[i + 1], tb[i], tb[i + 1], hb[i], hb[i + 1]) for i in range(K)]


def get_partition(K):
    return semantic_partition(K) if K <= 5 else proportional_partition(K)


# ==================== 时间惩罚系数（与旧管线一致） ====================
PENALTY_COEFFICIENT = 1.3

# ==================== 标签规则（方案B） ====================
PASS_LINE = 60.0  # grade < 60 → 挂科(1)；grade=0（缺考/无成绩）也视为挂科
