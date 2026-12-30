"""coupling from switching lines onto quiet analog nodes in an extracted block, largest first, and as millivolts on the quiet node if nothing held it (C_couple / C_total x swing): a warning list, not a result. The second list holds only lines that switch while the strobe is open, and the nodes that decide then. usage: couple.py cls14 [cls13]"""
import sys,re,collections; from pex import load
EDGE=r'stb|go|en|enb|seq_\w+|l\d_\w+|y\d|o\d|wta_[uwy]\w*'; SKIP=r'0|vss|vdd|vdda|vdd09|bias_\w+'
for b in sys.argv[1:]:
    C=load(b)[2]; T=collections.Counter(); K=collections.Counter(); it=C.items() if isinstance(C,dict) else C
    for q in it:
        (a,c),v=q if len(q)==2 else ((q[0],q[1]),q[2]); v=float(str(v).rstrip('fF')); T[a]+=v; T[c]+=v
        for x,y in((a,c),(c,a)):
            if re.fullmatch(EDGE,x) and not re.fullmatch(EDGE+'|'+SKIP,y): K[x,y]+=v
    print(b); [print(f'   {x:8s} -> {y:10s} {v:7.2f} fF of {T[y]:7.0f} fF wiring') for (x,y),v in K.most_common(26)]
    ST=r'stb|seq_\w+|l\d_\w+|y\d|go'; QU=r's\d_\w+|e\d|i\d|h\d+|c\d+|r[np]\d|vcm|vrh|nb|pb|wta_[ncqp]\d?|f\d|b\d'; T2=collections.Counter()
    for q in it:
        (a,c),v=q if len(q)==2 else ((q[0],q[1]),q[2]); v=float(str(v).rstrip('fF'))
        for x,y in((a,c),(c,a)):
            if re.fullmatch(ST,x) and re.fullmatch(QU,y): T2[x,y]+=v
    print('   during the strobe:',', '.join(f'{x}>{y} {v:.2f}' for (x,y),v in T2.most_common(22)))
