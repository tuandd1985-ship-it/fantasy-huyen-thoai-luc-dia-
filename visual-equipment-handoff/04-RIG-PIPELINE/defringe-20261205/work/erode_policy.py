# erosion policy per sprite (source resolution): thin structures get 0,
# everything else 1; tiny props (<46px min dim) get 0.
THIN = set('''s1_q06 s1_q07 s1_q08 s1_q09 s1_q10 s1_q11 s1_q12 s1_q16 s1_q17 s1_q18 s1_q19
s1_q51 s1_q52 s1_q53 s1_q54 s1_q55 s2_q08 s2_q09 s2_q10'''.split())
def erode_for(name, w, h):
    if name in THIN or min(w, h) < 46: return 0
    return 1
