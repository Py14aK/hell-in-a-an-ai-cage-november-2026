from itertools import combinations, product
import json

def roots():
    r = set()
    for i,j in combinations(range(8),2):
        for a,b in product((-2,2), repeat=2):
            v=[0]*8; v[i]=a; v[j]=b; r.add(tuple(v))
    for v in product((-1,1), repeat=8):
        if v.count(-1)%2==0: r.add(v)
    return r

def dot(a,b): return sum(x*y for x,y in zip(a,b))

def main():
    r=roots(); assert len(r)==240 and {dot(a,a) for a in r}=={8}
    checked=0
    for a,b in product(r, repeat=2):
        ab=dot(a,b); assert ab%4==0
        reflection=tuple(x-(ab//4)*y for x,y in zip(b,a))
        assert reflection in r
        checked+=1
    zero=(0,)*8
    prod_roots={a+zero for a in r}|{zero+a for a in r}
    mixed={a+b for a,b in product(r,repeat=2)}
    assert len(prod_roots)==480 and {dot(v,v) for v in prod_roots}=={8}
    assert len(mixed)==57600 and {dot(v,v) for v in mixed}=={16}
    assert not (prod_roots & mixed)
    print(json.dumps({'roots_per_factor':len(r),'product_roots':len(prod_roots),'mixed_vectors':len(mixed),'reflection_checks':checked,'reflection_failures':0,'coordinate_scale':2},indent=2))
if __name__=='__main__': main()
