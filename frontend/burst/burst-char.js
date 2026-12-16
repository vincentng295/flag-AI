/* Trích nguyên văn từ flag.html (ANI + drawChar) để animation burst dùng đúng hình dáng nhân vật trong game. */
const TC=['#2d7ff9','#ff5a5f'];
const ANI=[
 {n:'Cáo Lanh Lẹ',e:'🦊',k:'fox',f:'#f08a24',s:'#fff1dc'},
 {n:'Gấu Thép',e:'🐻',k:'bear',f:'#8b5a2b',s:'#d9b38c'},
 {n:'Thỏ Nhảy',e:'🐰',k:'rabbit',f:'#f6f2ee',s:'#ffd6e0'},
 {n:'Cú Thông Thái',e:'🦉',k:'owl',f:'#a67c52',s:'#e8d3b0'},
 {n:'Voi Khổng Lồ',e:'🐘',k:'elephant',f:'#9aa5b1',s:'#c9d1d9'},
 {n:'Cánh Cụt Băng',e:'🐧',k:'penguin',f:'#26324a',s:'#ffffff'},
 {n:'Mèo Ninja',e:'🐱',k:'cat',f:'#3a3f4f',s:'#e6e6ee'},
 {n:'Hổ Dũng Mãnh',e:'🐯',k:'tiger',f:'#f5a623',s:'#fff3d6'},
 {n:'Ếch Phép Thuật',e:'🐸',k:'frog',f:'#4cc35a',s:'#d8f5b8'},
 {n:'Đại Bàng Thiện Xạ',e:'🦅',k:'eagle',f:'#f3eee2',s:'#ffffff'}];
// Nhân vật vẽ kiểu hoạt hình đứng thẳng (không nhìn từ trên xuống): đầu to, thân mặc áo màu đội,
// lật trái/phải theo hướng ngắm; vũ khí cầm tay xoay theo hướng ngắm. Gốc toạ độ = tâm vùng va chạm, chân ở y≈+10.
function drawChar(c,x,y,a,tm,g,w,sw,dn,sh,up,mv,ph){
 const A=ANI[g|0]||ANI[0],k=A.k,L='#14306b',col=dn?'#9bb':TC[tm],dk=dn?'#789':(tm?'#b83238':'#1b57c4');
 const f=Math.cos(a)<0?-1:1,fu=dn?'#aab':A.f,sk=dn?'#dde':A.s,o=f*1.6,wh=dn?'#dde':'#fff',br=dn?'#aab':'#7b4a2b';
 /* hoạt ảnh đi: mq = mức di chuyển 0..1, P = pha bước chân; s = nhịp trái/phải, ab = nhịp nảy; mỗi loài có dáng đi riêng (ếch/thỏ nhảy, cánh cụt lạch bạch, voi/gấu đi nặng nề, mèo rón rén) */
 const mq=mv||0,P=ph||0,s=Math.sin(P)*mq,ab=Math.abs(Math.sin(P))*mq,hop=(k==='frog'?3.4:k==='rabbit'?2.6:k==='cat'?1.1:1.7)*ab,
  sw2=s*(k==='penguin'?.15:(k==='bear'||k==='elephant')?.075:k==='cat'?.03:.05),tw=Math.sin(P*.8)*(.12+.18*mq),idle=Math.sin(P)*.5*(1-mq);
 c.save();c.translate(x,y-hop);c.lineJoin='round';c.lineCap='round';c.strokeStyle=L;c.lineWidth=2.2;
 const circ=(px,py,r,fc,st)=>{c.fillStyle=fc;c.beginPath();c.arc(px,py,r,0,7);c.fill();if(st!==0)c.stroke()};
 const ell=(px,py,rx,ry,rot,fc,st)=>{c.fillStyle=fc;c.beginPath();c.ellipse(px,py,rx,ry,rot,0,7);c.fill();if(st!==0)c.stroke()};
 const tri=(p,fc,st)=>{c.fillStyle=fc;c.beginPath();c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.closePath();c.fill();if(st!==0)c.stroke()};
 const rr=(px,py,ww,hh,r,fc)=>{c.fillStyle=fc;c.beginPath();c.roundRect(px,py,ww,hh,r);c.fill();c.stroke()};
 const line=(p,st,lw)=>{c.strokeStyle=st;c.lineWidth=lw;c.beginPath();c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.stroke();c.strokeStyle=L;c.lineWidth=2.2};
 const eye=(px,py,r)=>{circ(px+o*.4,py,r,'#222',0);circ(px+o*.4-.5,py-.6,r*.35,'#fff',0)};
 const weapon=()=>{c.save();c.translate(f*10,3);c.rotate(a);if(f<0)c.scale(1,-1);
  if(w===1){const p=sw>0?1-sw:-1,ang=p<0?.3:-1+p*2;c.rotate(ang);
   if(sw>0){c.strokeStyle='rgba(255,255,255,.8)';c.lineWidth=4;c.beginPath();c.arc(-13,-6,48,-1.2,1.2);c.stroke()}
   c.strokeStyle=L;c.lineWidth=2.5;c.fillStyle='#8a5a2b';c.beginPath();c.roundRect(-3,-2.5,11,5,2);c.fill();c.stroke();
   c.fillStyle='#ffd23f';c.beginPath();c.roundRect(7,-7,4,14,2);c.fill();c.stroke();
   c.fillStyle=tm?'#ffb3b6':'#a9ccff';c.beginPath();c.roundRect(11,-3.5,27,7,3.5);c.fill();c.stroke();
  }else if(w===2){c.strokeStyle=L;c.lineWidth=2.5;c.fillStyle='#4b5563';c.beginPath();c.roundRect(-6,-5,30,10,4);c.fill();c.stroke();
   c.fillStyle=tm?'#ff5a5f':'#2d7ff9';c.fillRect(2,-5,5,10);c.fillStyle='#ffb800';c.beginPath();c.moveTo(24,-4);c.lineTo(33,0);c.lineTo(24,4);c.closePath();c.fill();c.stroke();
   c.fillStyle='#fff';c.beginPath();c.arc(-6,0,3,0,7);c.fill()
  }else{c.strokeStyle=L;c.lineWidth=2.5;c.fillStyle='#ffd23f';c.beginPath();c.roundRect(-3,-4.5,19,9,3);c.fill();c.stroke();
   c.fillStyle='#35c6e8';c.beginPath();c.roundRect(2,-9,8,5,2);c.fill();c.stroke();
   c.fillStyle='rgba(130,210,255,.95)';c.beginPath();c.arc(22,0,6.5,0,7);c.fill();c.stroke();
   c.fillStyle='#fff';c.beginPath();c.arc(20,-2,1.8,0,7);c.fill()}
  c.restore();circ(f*10,3,3.3,fu)};
 // đuôi (sau thân)
 if(k==='fox'){ell(-f*12,4,9,4.6,-f*.5+f*tw,fu);ell(-f*18,1+tw*8,3.2,2.8,-f*.5,wh,0)}
 else if(k==='rabbit')circ(-f*9,8-ab*1.2,3.4,wh);
 else if(k==='cat'||k==='tiger'){const t=[-f*7,7,-f*15,7+tw*5,-f*16,-3+tw*14];line(t,L,6.5);line(t,fu,3.8)}
 else if(k==='bear'||k==='elephant')circ(-f*8,7,2.8,fu);
 else if(k==='owl'||k==='eagle')tri([-f*5,5,-f*14,9,-f*12,3],k==='eagle'?br:fu);
 // chân, thân (áo màu đội), tay còn lại
 const ft=k==='penguin'?(dn?'#bba':'#ff9f1c'):(k==='eagle'||k==='owl')?(dn?'#bba':'#ffbf1f'):fu;
 const hp=k==='frog'||k==='rabbit',l1=hp?0:Math.max(0,s),l2=hp?0:Math.max(0,-s),sp2=hp?ab*1.6:0;ell(-5-sp2+(hp?0:s*1.6),9-l1*2.6,4.4,2.7,0,ft);ell(5+sp2-(hp?0:s*1.6),9-l2*2.6,4.4,2.7,0,ft);
 c.save();c.translate(0,10);c.rotate(sw2);c.translate(0,-10);
 rr(-8,-3,16,13,5,col);line([-6,7.6,6,7.6],dk,2);line([-3.2,-3,0,1,3.2,-3],'#fff',1.8);
 const ac=k==='eagle'?br:k==='owl'?(dn?'#aab':'#8a6540'):fu;ell(-f*9.5,2.5-s*1.4,3,6,-f*.25-f*s*.45,ac);c.restore();
 const behind=Math.sin(a)<0; // ngắm lên: vũ khí nằm sau đầu
 if(behind)weapon();
 // đầu (gốc toạ độ dời lên cổ)
 c.save();c.translate(20*Math.sin(sw2),-10+20*(Math.cos(sw2)-1)+idle-ab*(k==='penguin'?0:.6));c.rotate(sw2*.7);
 for(const m of[-1,1]){
  if(k==='fox'){tri([m*3,-8,m*8.5,-17,m*10,-5],fu);tri([m*5.2,-8.5,m*8.3,-14,m*9,-6.5],dn?'#889':'#3a2108',0)}
  else if(k==='cat'){tri([m*3.5,-8,m*8.5,-16,m*10,-5],fu);tri([m*5.5,-8.5,m*8.4,-13.5,m*9,-6.5],dn?'#cbd':'#ff9fb8',0)}
  else if(k==='owl')tri([m*4,-9,m*8,-16.5,m*9.5,-7],fu);
  else if(k==='bear'||k==='tiger'){circ(m*8,-8.5,4.2,fu);circ(m*8,-8.5,2,sk,0)}
  else if(k==='rabbit'){ell(m*4.6,-17+ab*.8,3.3,8,m*.12-f*ab*.3,fu);ell(m*4.6,-16.5+ab*.8,1.6,6,m*.12-f*ab*.3,dn?'#cbd':'#ffb6c8',0)}
  else if(k==='elephant'){ell(m*12.5,0,6.5,8,m*(.2+Math.sin(P*.6+m)*.1*(.3+mq)),fu);ell(m*12.5,0,3.8,5.5,m*(.2+Math.sin(P*.6+m)*.1*(.3+mq)),dn?'#cbd':'#e6a5b0',0)}}
 if(k==='fox'){ell(0,0,11.5,10,0,fu);for(const m of[-1,1])ell(m*7.2,3.4,4.8,4,0,sk,0);ell(o*.6,3.4,4.8,3.8,0,sk,0);
  circ(o*.8,2,1.9,'#222',0);for(const m of[-1,1])eye(m*4.8,-2.4,1.6)}
 else if(k==='bear'){circ(0,0,11,fu);ell(o*.6,3.6,5.2,4.2,0,sk);circ(o*.8,2,2,'#222',0);for(const m of[-1,1])eye(m*4.6,-2.6,1.6)}
 else if(k==='rabbit'){ell(0,0,10.5,9.5,0,fu);ell(o*.6,3.6,4.4,3.5,0,sk,0);circ(o*.8,2,1.5,dn?'#99a':'#e75480',0);
  rr(o*.6-1.3,4.4,2.6,2.8,.8,'#fff');for(const m of[-1,1]){eye(m*4.3,-2.4,1.6);circ(m*7.6,3,2,dn?'rgba(150,150,170,.4)':'rgba(255,120,150,.45)',0)}}
 else if(k==='owl'){ell(0,0,11.5,10.5,0,fu);for(const m of[-1,1]){circ(m*5.2,-1,5.4,sk);circ(m*5.2+o*.5,-1,2.7,'#222',0);circ(m*5.2+o*.5-.8,-1.9,.9,'#fff',0)}
  tri([-2.2+o*.5,3.2,2.2+o*.5,3.2,o*.5,8],dn?'#bba':'#ffbf1f')}
 else if(k==='elephant'){circ(0,0,11,fu);const tk=[o*.6,1,o*.6+s*.8,9,o*.6+f*3.2+s*2.2,13-ab*.6];line(tk,L,7.8);line(tk,fu,5);for(const m of[-1,1])eye(m*4.8,-3.2,1.6)}
 else if(k==='penguin'){circ(0,0,11,fu);ell(o*.5,2.2,8,7.4,0,sk,0);for(const m of[-1,1]){eye(m*3.8,.2,1.5);circ(m*7,3.6,1.8,dn?'rgba(150,150,170,.4)':'rgba(255,140,160,.5)',0)}
  tri([-2.6+o*.5,3.6,2.6+o*.5,3.6,o*.5,7.8],dn?'#bba':'#ff9f1c')}
 else if(k==='cat'){ell(0,0,11,10,0,fu);ell(o*.6,4,4.6,3.4,0,sk,0);
  rr(-11,-8.6,22,4.6,2,dn?'#a99':'#e63946');for(const m of[-1,1])tri([m*10.5,-6.5,m*17,-10.5+Math.sin(P*1.3+m)*1.6*mq,m*16,-4.5+Math.sin(P*1.3+m)*1.2*mq],dn?'#a99':'#e63946');
  for(const m of[-1,1]){ell(m*4.6+o*.5,-1.4,3,2.1,0,'#fff',0);ell(m*4.6+o*.9,-1.4,.9,1.8,0,'#222',0)}
  circ(o*.8,2.4,1.2,dn?'#99a':'#ff7eb6',0);for(const m of[-1,1]){line([m*8,3.8,m*14,2.4],'#fff',1);line([m*8,4.6,m*14,6.4],'#fff',1)}}
 else if(k==='tiger'){ell(0,0,11.5,10.5,0,fu);const sc=dn?'#778':'#3a2208';
  line([0,-10,0,-6],sc,2);line([-3.6,-9.6,-3,-6.4],sc,2);line([3.6,-9.6,3,-6.4],sc,2);
  for(const m of[-1,1]){line([m*11.2,-1,m*7.6,0],sc,2);line([m*11,3,m*8,3],sc,2)}
  ell(o*.6,3.8,5,3.8,0,sk,0);circ(o*.8,2.2,1.8,dn?'#99a':'#ff6b81',0);for(const m of[-1,1])eye(m*4.6,-2.6,1.6)}
 else if(k==='frog'){ell(0,1.5,12,8.6,0,fu);
  for(const m of[-1,1]){circ(m*6.6,-7,4.7,fu);circ(m*6.6+o*.3,-7,3,'#fff',0);circ(m*6.6+o*.8,-7,1.6,'#222',0);circ(m*8.2,4,2,dn?'rgba(150,150,170,.4)':'rgba(255,120,150,.5)',0)}
  c.strokeStyle=L;c.lineWidth=1.7;c.beginPath();c.arc(o*.4,1.2,6.4,.25,Math.PI-.25);c.stroke();c.lineWidth=2.2}
 else if(k==='eagle'){tri([-4,-9,0,-15.5,1.5,-9.5],fu);ell(0,0,10.5,10,0,fu);
  for(const m of[-1,1]){circ(m*4.8+o*.4,-2,2.8,dn?'#cbb':'#ffd23f',0);circ(m*4.8+o*.6,-2,1.6,'#222',0);line([m*2,-6,m*8,-3.4],dn?'#778':'#5a3a1c',2)}
  tri([-3.4+o*.5,.4,3.4+o*.5,.4,o*.5+.8,9],dn?'#bba':'#ffc21a')}
 c.restore();
 if(!behind)weapon();
 // vùng chắn của khiên (hiển thị trên mặt đất theo hướng ngắm)
 if(sh){c.save();c.translate(0,3);c.rotate(a);const A2=1.15+.12*(up|0);c.fillStyle='rgba(140,210,255,.16)';c.beginPath();c.moveTo(0,0);c.arc(0,0,40,-A2,A2);c.closePath();c.fill();
  c.strokeStyle='rgba(140,210,255,.6)';c.lineWidth=2;c.beginPath();c.arc(0,0,40,-A2,A2);c.stroke();
  c.translate(24,0);c.strokeStyle=L;c.lineWidth=2.5;c.fillStyle=dn?'#9bb':col;c.beginPath();c.roundRect(-6,-20,12,40,6);c.fill();c.stroke();
  c.fillStyle='#fff';c.beginPath();c.roundRect(-2,-12,4,24,2);c.fill();c.restore()}
 c.restore()}
