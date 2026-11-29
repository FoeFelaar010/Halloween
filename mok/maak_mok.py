import math, struct
# Mok-afmetingen (mm)
H=100; WALL=4; BASE=6; N=96
def r_out(z):  # licht bolle mok: smal onder, breedst rond 2/3, iets in bij rand
    t=z/H; return 32+12*math.sin(t*math.pi*0.75)-2*t
tris=[]
def quad(a,b,c,d): tris.extend([(a,b,c),(a,c,d)])
# profiel: (r,z) van buitenbodem -> buitenrand -> binnen -> binnenbodem
prof=[(0,0)]+[(r_out(H*i/40),H*i/40) for i in range(41)]
prof+= [(r_out(H*i/40)-WALL,H*i/40) for i in range(40,int(40*BASE/H)-1,-1) if H*i/40>=BASE]
prof+= [(r_out(BASE)-WALL,BASE),(0,BASE)]
def P(r,z,a): return (r*math.cos(a),r*math.sin(a),z)
for k in range(N):
    a0=2*math.pi*k/N; a1=2*math.pi*(k+1)/N
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        quad(P(r0,z0,a0),P(r0,z0,a1),P(r1,z1,a1),P(r1,z1,a0))
# oor: buis langs een D-vormige boog aan de +x kant
def path(t):  # t 0..1
    a=-math.pi/2+math.pi*t
    return (r_out(50)-3+26*math.cos(a), 0, 50+30*math.sin(a))
M=64;S=24;R=5.5;rh=4  # ovale doorsnede
pts=[path(i/M) for i in range(M+1)]
rings=[]
for i,p in enumerate(pts):
    q=pts[min(i+1,M)]; o=pts[max(i-1,0)]
    tx,tz=q[0]-o[0],q[2]-o[2]; L=math.hypot(tx,tz); tx/=L; tz/=L
    nx,nz=-tz,tx  # normaal in xz-vlak, y is binormaal
    rings.append([(p[0]+R*math.cos(2*math.pi*j/S)*nx, rh*math.sin(2*math.pi*j/S), p[2]+R*math.cos(2*math.pi*j/S)*nz) for j in range(S)])
for i in range(M):
    for j in range(S):
        quad(rings[i][j],rings[i+1][j],rings[i+1][(j+1)%S],rings[i][(j+1)%S])
for ring,rev in ((rings[0],True),(rings[-1],False)):  # doppen
    c=tuple(sum(v[k] for v in ring)/S for k in range(3))
    for j in range(S):
        a,b=ring[j],ring[(j+1)%S]; tris.append((c,b,a) if rev else (c,a,b))
def nrm(a,b,c):
    u=[b[i]-a[i] for i in range(3)]; v=[c[i]-a[i] for i in range(3)]
    n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]); l=math.sqrt(sum(x*x for x in n)) or 1
    return tuple(x/l for x in n)
tris=[t for t in tris if nrm(*t)!=(0,0,0) and len({t[0],t[1],t[2]})==3]
with open('mok.stl','wb') as f:
    f.write(b'Kerstmok'.ljust(80,b' ')); f.write(struct.pack('<I',len(tris)))
    for t in tris: f.write(struct.pack('<12fH',*nrm(*t),*t[0],*t[1],*t[2],0))
print(len(tris),'driehoeken')
