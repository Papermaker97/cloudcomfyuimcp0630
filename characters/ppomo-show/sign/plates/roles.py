import sys,re,collections
for f in sys.argv[1:]:
    t=collections.Counter(); role=None; e=0.0; rel=False
    for L in open(f):
        if L.startswith(';TYPE:'): role=L[6:].strip(); continue
        if L.startswith('M83'): rel=True
        if L.startswith('M82'): rel=False
        if L.startswith('G92') and ' E' in L: e=float(re.search(r' E([-\d.]+)',L).group(1)); continue
        if L.startswith('G1') and ' E' in L:
            v=float(re.search(r' E([-\d.]+)',L).group(1)); d=v if rel else v-e; e=e+d if rel else v
            if d>0 and role: t[role]+=d
    tot=sum(t.values()); print(f, {k:round(v/tot*100) for k,v in t.most_common(6)})
