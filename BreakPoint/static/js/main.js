(function(){
 const el=document.getElementById('break-even-chart'); if(!el)return;
 const p=Number(el.dataset.price),v=Number(el.dataset.variable),f=Number(el.dataset.fixed),q=Math.max(1,Number(el.dataset.quantity));
 const maxQ=Math.max(q*1.25,Number(el.dataset.breakEven||0)*1.25,10), maxY=Math.max(p*maxQ,(v*maxQ+f))*1.12;
 const W=850,H=270,L=55,R=20,T=18,B=38, iw=W-L-R,ih=H-T-B;
 const x=n=>L+n/maxQ*iw,y=n=>T+ih-n/maxY*ih;
 const path=(fn)=>Array.from({length:41},(_,i)=>`${i?'L':'M'}${x(maxQ*i/40).toFixed(1)},${y(fn(maxQ*i/40)).toFixed(1)}`).join(' ');
 let grid='';for(let i=0;i<=4;i++){let yy=T+ih*i/4;grid+=`<line x1="${L}" y1="${yy}" x2="${W-R}" y2="${yy}" stroke="#edf0f5"/><text x="${L-9}" y="${yy+4}" text-anchor="end" fill="#98a3b4" font-size="10">${Math.round(maxY*(4-i)/4).toLocaleString('ru-RU')}</text>`}
 const be=el.dataset.breakEven;let mark='';if(be!==''){let bx=x(Number(be)),by=y(p*Number(be));mark=`<line x1="${bx}" y1="${T}" x2="${bx}" y2="${T+ih}" stroke="#20a477" stroke-dasharray="5 5"/><circle cx="${bx}" cy="${by}" r="5" fill="#20a477"/><text x="${Math.min(bx+8,W-150)}" y="${Math.max(by-10,15)}" fill="#16865d" font-size="11">Точка безубыточности</text>`}
 el.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="График выручки и общих затрат">${grid}<path d="${path(n=>p*n)}" fill="none" stroke="#2867d8" stroke-width="3" stroke-linecap="round"/><path d="${path(n=>v*n+f)}" fill="none" stroke="#ef9c45" stroke-width="3" stroke-linecap="round"/>${mark}<text x="${L}" y="${H-9}" fill="#98a3b4" font-size="10">0</text><text x="${W-R}" y="${H-9}" text-anchor="end" fill="#98a3b4" font-size="10">${Math.round(maxQ).toLocaleString('ru-RU')} шт.</text></svg>`;
})();
