import numpy as np, json, collections
D='/tmp/spec/scan/'
m=json.load(open(D+'meta.json')); names=np.array(m['names']+['?']); GX0,GZ0,GX1,GZ1,ST=m['grid']
lab=np.load('/tmp/spec/out/landlab.npy'); L=json.load(open('/tmp/spec/out/lands_raw.json'))
F=np.load(D+'F.npy'); B=np.load(D+'B.npy'); USI=np.load(D+'USI.npy'); T=np.load(D+'T.npy')
GI=np.where(B>-900,USI,F)
pl=json.loads(json.load(open('/tmp/sky/props/out/dp.json'))['places_json'])
def lid(x,z):
    i=(z-GZ0)//ST; j=(x-GX0)//ST
    if 0<=i<lab.shape[0] and 0<=j<lab.shape[1]: return int(lab[int(i),int(j)])
    return 0
byl=collections.defaultdict(list)
for p in pl: byl[lid(p['at']['x'],p['at']['z'])].append(p['name'])
for o in L:
    msk=lab==o['id']
    c=collections.Counter(names[GI[msk]].tolist()).most_common(6)
    t=collections.Counter(names[T[msk]].tolist()).most_common(6)
    o['ground_blocks']=c; o['top_blocks']=t; o['places']=byl.get(o['id'],[])
    print(o['id'],o['bbox'],o['area_m2']//10000,'ha', c[:4], '|', [k for k,_ in t[:4]], '|', o['places'][:8])
print('sea places', byl.get(0,[])[:40])
json.dump(L,open('/tmp/spec/out/lands_raw.json','w'))
