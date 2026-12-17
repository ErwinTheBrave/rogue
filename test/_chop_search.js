(() => {
const fov=(75)*Math.PI/180;
const proj=M4.persp(fov,VW/VH,0.05,70);
const xf=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12]*p[3],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13]*p[3],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]*p[3],m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15]*p[3]];
const B0=[-0.25,-0.35,-0.40];
function mat(p,st){
  const lerp=(a,b,t)=>a+(b-a)*t;
  let rx0,ry0,rz0,thrust,ox,oy,orx,orz;
  if(st<0.13){const e=1-Math.pow(1-st/0.13,3);
    rx0=lerp(p[0],p[5],e);ry0=lerp(p[1],p[6],e);rz0=lerp(p[2],p[7],e);
    thrust=lerp(p[3],p[8],e);ox=p[9]*e;oy=p[10]*e;
    orx=lerp(p[11],p[15],e);orz=lerp(p[13],p[17],e);
  }else{const e=(st-0.13)/0.17,k=e*e*(3-2*e);
    rx0=lerp(p[5],B0[0],k);ry0=lerp(p[6],B0[1],k);rz0=lerp(p[7],B0[2],k);
    thrust=lerp(p[8],0,k);ox=p[9]*(1-k);oy=p[10]*(1-k);
    orx=lerp(p[15],0,k);orz=lerp(p[17],0,k);
  }
  let M=M4.trans(ox,oy,thrust);
  M=M4.mul(M,M4.rotX(orx));M=M4.mul(M,M4.rotZ(orz));
  M=M4.mul(M,M4.trans(0.30,-0.28,-0.50));
  M=M4.mul(M,M4.rotY(-50*Math.PI/180));
  M=M4.mul(M,M4.rotY(ry0));M=M4.mul(M,M4.rotZ(rz0));M=M4.mul(M,M4.rotX(rx0));
  M=M4.mul(M,M4.rotY(-26*Math.PI/180));
  return M4.mul(M,M4.scale(0.66));
}
// p = [aRx,aRy,aRz,aTh,bRx,bRy,bRz,bTh,dx,dy,oax,orzA,ory(0),obx,0,obz, 0,0] -> use explicit indices below
// simpler: p = [aRx,aRy,aRz,aTh,bRx,bRy,bRz,bTh,dx,dy,oax,oaz,obx,obz]
function M2(p,st){
  const lerp=(a,b,t)=>a+(b-a)*t;
  let rx0,ry0,rz0,thrust,ox,oy,orx,orz;
  if(st<0.13){const e=1-Math.pow(1-st/0.13,3);
    rx0=lerp(p[0],p[4],e);ry0=lerp(p[1],p[5],e);rz0=lerp(p[2],p[6],e);
    thrust=lerp(p[3],p[7],e);ox=p[8]*e;oy=p[9]*e;
    orx=lerp(p[10],p[12],e);orz=lerp(p[11],p[13],e);
  }else{const e=(st-0.13)/0.17,k=e*e*(3-2*e);
    rx0=lerp(p[4],B0[0],k);ry0=lerp(p[5],B0[1],k);rz0=lerp(p[6],B0[2],k);
    thrust=lerp(p[7],0,k);ox=p[8]*(1-k);oy=p[9]*(1-k);
    orx=lerp(p[12],0,k);orz=lerp(p[13],0,k);
  }
  let M=M4.trans(ox,oy,thrust);
  M=M4.mul(M,M4.rotX(orx));M=M4.mul(M,M4.rotZ(orz));
  M=M4.mul(M,M4.trans(0.30,-0.28,-0.50));
  M=M4.mul(M,M4.rotY(-50*Math.PI/180));
  M=M4.mul(M,M4.rotY(ry0));M=M4.mul(M,M4.rotZ(rz0));M=M4.mul(M,M4.rotX(rx0));
  M=M4.mul(M,M4.rotY(-26*Math.PI/180));
  return M4.mul(M,M4.scale(0.66));
}
const idle=M2([0,0,0,0,0,0,0,0,0,0,0,0,0,0],0.5);
const iTip=xf(M4.mul(proj,idle),[0,0.72,0,1]);
const idleTip=[iTip[0]/iTip[3],iTip[1]/iTip[3]];
function score(p){
  let s=0,minGz=9;let prev=null,prevNdc=null;
  for(let st=0;st<=0.301;st+=0.01){
    const M=M2(p,Math.min(st,0.2999));
    const T=xf(M4.mul(proj,M),[0,0.72,0,1]),G=xf(M4.mul(proj,M),[0,0,0,1]),no=xf(M,[0,0,1,0]);
    const gz=-M[14]; if(gz<minGz)minGz=gz;
    if(gz<-0.2)s+=40; // grip behind/near camera plane
    const nx=T[0]/T[3],ny=T[1]/T[3];
    if(st<=0.135&&Math.abs(no[2])<0.45)s+=10;
    if(prev){s+=Math.abs(nx-prev[0])*6+Math.abs(ny-prev[1])*6;if(Math.abs(nx-prev[0])>0.5||Math.abs(ny-prev[1])>0.5)s+=60;}
    prev=[nx,ny];
    if(st<=0.005){if(ny<0.30||Math.abs(nx)>0.45)s+=30;}
    if(st>=0.125&&st<=0.14){if(ny>-0.30||ny<-0.9||Math.abs(nx)>0.5)s+=30;}
    if(st>=0.29){s+=Math.abs(nx-idleTip[0])*20+Math.abs(ny-idleTip[1])*20;}
    if(st<0.13&&prevNdc&&ny>prevNdc[1]+0.05)s+=8;
    prevNdc=[nx,ny];
  }
  return [s,minGz];
}
const R=(a,b)=>a+Math.random()*(b-a);
let best=null,bs=1e9;
const seeds=[[ -0.2,0,0.4,0.2,-0.2,-0.1,-2.6,-0.3,0,-0.05,0.2,0.4,-0.2,-0.4]];
for(let it=0;it<40000;it++){
  const p=it<seeds.length?seeds[it].slice():[R(-0.6,0.4),R(-0.6,0.2),R(-0.5,1.4),R(-0.2,0.5),R(-0.6,0.6),R(-0.6,0.2),R(-3.2,-1.2),R(-0.6,0.1),R(-0.15,0.15),R(-0.15,0.05),R(-0.6,0.6),R(-0.8,0.8),R(-0.6,0.6),R(-0.8,0.8)];
  const [s,gz]=score(p);
  const tot=s+(gz<-0.2?( -gz)*10:0);
  if(tot<bs){bs=tot;best=p;}
}
const [s,gz]=score(best);
return {score:s,minGz:gz,best:best.map(v=>Math.round(v*1000)/1000),idleTip:idleTip.map(v=>Math.round(v*100)/100)};})()