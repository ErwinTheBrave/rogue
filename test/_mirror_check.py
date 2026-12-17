import math,re
src=open('rogue.html',encoding='utf-8').read()
def mul(a,b):
    o=[0]*16
    for c in range(4):
        for r in range(4):
            o[c*4+r]=sum(a[k*4+r]*b[c*4+k] for k in range(4))
    return o
def T(x,y,z):return [1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1]
def RX(t):
    c,s=math.cos(t),math.sin(t);return [1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]
def RY(t):
    c,s=math.cos(t),math.sin(t);return [c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]
def RZ(t):
    c,s=math.cos(t),math.sin(t);return [c,s,0,0,-s,c,0,0,0,0,1,0,0,0,0,1]
def S(v):return [v,0,0,0,0,v,0,0,0,0,v,0,0,0,0,1]
def P(M,v):
    x,y,z=v
    return (M[0]*x+M[4]*y+M[8]*z+M[12],M[1]*x+M[5]*y+M[9]*z+M[13])
def pose(st,sw):
    lerp=lambda a,b,t:a+(b-a)*t
    A,B=sw['A'],sw['B']
    if st<0.13:
        e=st/0.13
        return (lerp(A[0],B[0],e),lerp(A[1],B[1],e),lerp(A[2],B[2],e),lerp(A[3],B[3],e),
                lerp(0,sw['d'][0],e),lerp(0,sw['d'][1],e),
                lerp(0,sw['oA'][0],e),lerp(0,sw['oA'][1],e),lerp(0,sw['oA'][2],e),
                lerp(sw['rA'],sw['rB'],e),sw['mx'])
    e=min(1,(st-0.13)/0.17);k=e*e*(3-2*e)
    return (lerp(B[0],-0.25,k),lerp(B[1],-0.35,k),lerp(B[2],-0.40,k),lerp(B[3],0,k),
            lerp(sw['d'][0],0,k),lerp(sw['d'][1],0,k),
            lerp(sw['oB'][0],0,k),lerp(sw['oB'][1],0,k),lerp(sw['oB'][2],0,k),
            lerp(sw['rB'],-26,k),sw['mx']+(1-sw['mx'])*k)
def chain(p):
    rx,ry,rz,th,ox,oy,orx,ory,orz,rl,mxe=p
    M=T(ox,oy,th)
    for R in (RX(orx),RY(ory),RZ(orz)):M=mul(M,R)
    M=mul(M,T(0.30*mxe,-0.28,-0.50))
    M=mul(M,RY(-50*math.pi/180))
    for R in (RY(ry),RZ(rz),RX(rx)):M=mul(M,R)
    M=mul(M,RY(rl*math.pi/180))
    return mul(M,S(0.66))
rows=re.findall(r"\{A:\[([^\]]+)\],B:\[([^\]]+)\],d:\[([^\]]+)\],oA:\[([^\]]+)\],oB:\[([^\]]+)\],rA:\s*(-?[\d.]+),rB:\s*(-?[\d.]+),mx:\s*(-?\d+)\}",src)
f=lambda s:[float(x) for x in s.split(',')]
SW=[dict(A=f(a),B=f(b),d=f(d),oA=f(oa),oB=f(ob),rA=float(ra),rB=float(rb),mx=float(mx)) for a,b,d,oa,ob,ra,rb,mx in rows]
def pts(st,sw):
    p=pose(st,sw);M=chain(p)
    return [P(M,(0,0.72,0)),P(M,(0.30*p[10],-0.28,-0.50))]
worst=0.0
for i in range(14):
    st=0.13*i/13
    a,b=pts(st,SW[0]),pts(st,SW[1])
    for j in range(2):
        worst=max(worst,abs(a[j][0]+b[j][0]),abs(a[j][1]-b[j][1]))
print('rows',len(SW),'max mirror deviation:',round(worst,4))
for k in (2,3):
    for st in (0.0,0.065,0.13):
        p=pts(st,SW[k])[0]
        print(f'k{k} st={st}: tip ({p[0]:+.2f},{p[1]:+.2f})')
p=pose(0.13,SW[3]);M=chain(p)
o=P(M,(0,0,0));t=P(M,(0,0.72,0))
L=max(1e-9,((t[0]-o[0])**2+(t[1]-o[1])**2)**0.5)
print('k3 screen dir:',round((t[0]-o[0])/L,2),round((t[1]-o[1])/L,2))
