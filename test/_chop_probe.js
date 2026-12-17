(() => {
const fov=(75)*Math.PI/180;
const proj=M4.persp(fov,VW/VH,0.05,70);
const B0=[-0.25,-0.35,-0.40];
const S={A:[-0.50,-0.10,0.05,0.15],B:[2.20,-0.10,-0.05,-0.35],d:[0.00,-0.06],oA:[-0.90,0,0],oB:[0.50,0,0],rA:-26,rB:-26};
const DUR=0.3, lerp=(a,b,t)=>a+(b-a)*t;
const xf=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12]*p[3],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13]*p[3],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]*p[3],m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15]*p[3]];
const out=[];
for(const st of [0,0.02,0.06,0.10,0.13,0.17,0.22,0.28]){
  let rx0,ry0,rz0,thrust,ox,oy,orx,orz,rl0;
  if(st<DUR){
    if(st<0.13){const e=1-Math.pow(1-st/0.13,3);
      rx0=lerp(S.A[0],S.B[0],e);ry0=lerp(S.A[1],S.B[1],e);rz0=lerp(S.A[2],S.B[2],e);
      thrust=lerp(S.A[3],S.B[3],e);ox=S.d[0]*e;oy=S.d[1]*e;
      orx=lerp(S.oA[0],S.oB[0],e);orz=lerp(S.oA[2],S.oB[2],e);rl0=lerp(S.rA,S.rB,e);
    }else{const e=(st-0.13)/(DUR-0.13),k=e*e*(3-2*e);
      rx0=lerp(S.B[0],B0[0],k);ry0=lerp(S.B[1],B0[1],k);rz0=lerp(S.B[2],B0[2],k);
      thrust=lerp(S.B[3],0,k);ox=S.d[0]*(1-k);oy=S.d[1]*(1-k);
      orx=lerp(S.oB[0],0,k);orz=lerp(S.oB[2],0,k);rl0=lerp(S.rB,-26,k);
    }
  } else {rx0=B0[0];ry0=B0[1];rz0=B0[2];thrust=0;ox=0;oy=0;orx=0;orz=0;rl0=-26;}
  let M=M4.trans(ox,oy,thrust);
  M=M4.mul(M,M4.rotX(orx));M=M4.mul(M,M4.rotZ(orz));
  M=M4.mul(M,M4.trans(0.30,-0.28,-0.50));
  M=M4.mul(M,M4.rotY(-50*Math.PI/180));
  M=M4.mul(M,M4.rotY(ry0));M=M4.mul(M,M4.rotZ(rz0));M=M4.mul(M,M4.rotX(rx0));
  M=M4.mul(M,M4.rotY(rl0*Math.PI/180));
  M=M4.mul(M,M4.scale(0.66));
  const MVP=M4.mul(proj,M);
  const T=xf(MVP,[0,0.72,0,1]), G=xf(MVP,[0,0,0,1]);
  const ax=xf(M,[0,1,0,0]), no=xf(M,[0,0,1,0]);
  out.push({st:+st.toFixed(2),
    tipNDC:[+(T[0]/T[3]).toFixed(2),+(T[1]/T[3]).toFixed(2)],
    gripNDC:[+(G[0]/G[3]).toFixed(2),+(G[1]/G[3]).toFixed(2)],
    bladeAxisView:[+ax[0].toFixed(2),+ax[1].toFixed(2),+ax[2].toFixed(2)],
    faceNormalView:[+no[0].toFixed(2),+no[1].toFixed(2),+no[2].toFixed(2)]});
}
return out;})()