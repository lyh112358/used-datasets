#Func_offline_gradeinfo.py
def computegrade(rank1, rank2, whole):
    grade = 0
    gra_1 = 40
    gra_2 = 20
    if rank1 <= float(whole) * 0.05:
        grade += gra_1
    elif rank1 <= float(whole) * 0.1:
        grade += gra_1 * 0.95
    elif rank1 <= float(whole) * 0.15:
        grade += gra_1 * 0.9
    elif rank1 <= float(whole) * 0.3:
        grade += gra_1 * 0.85
    elif rank1 <= float(whole) * 0.5:
        grade += gra_1 * 0.8
    elif rank1 <= float(whole) * 0.65:
        grade += gra_1 * 0.75
    elif rank1 <= float(whole) * 0.8:
        grade += gra_1 * 0.7
    elif rank1 <= float(whole) * 0.85:
        grade += gra_1 * 0.65
    elif rank1 <= float(whole) * 0.90:
        grade += gra_1 * 0.6
    elif rank1 <= float(whole) * 0.95:
        grade += gra_1 * 0.4
    else:
        grade += gra_1 * 0.3

    if rank2 <= float(whole) * 0.05:
        grade += gra_2
    elif rank2 <= float(whole) * 0.1:
        grade += gra_2 * 0.95
    elif rank2 <= float(whole) * 0.15:
        grade += gra_2 * 0.9
    elif rank2 <= float(whole) * 0.3:
        grade += gra_2 * 0.85
    elif rank2 <= float(whole) * 0.5:
        grade += gra_2 * 0.8
    elif rank2 <= float(whole) * 0.65:
        grade += gra_2 * 0.75
    elif rank2 <= float(whole) * 0.8:
        grade += gra_2 * 0.7
    elif rank2 <= float(whole) * 0.85:
        grade += gra_2 * 0.65
    elif rank2 <= float(whole) * 0.90:
        grade += gra_2 * 0.6
    elif rank2 <= float(whole) * 0.95:
        grade += gra_2 * 0.4
    else:
        grade += gra_2 * 0.3

    return grade
