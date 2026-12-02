if ('serviceWorker' in navigator) { window.addEventListener('load', () => navigator.serviceWorker.register('/service-worker.js').catch(()=>{})); }
const d=document.getElementById('startDate'); if(d && !d.value) d.value=new Date().toISOString().slice(0,10);

document.getElementById('convertNether')?.addEventListener('click',()=>{const x=Number(document.getElementById('overX').value||0),z=Number(document.getElementById('overZ').value||0);document.getElementById('netherResult').textContent='Nether: X '+Math.floor(x/8)+' · Z '+Math.floor(z/8);});
document.getElementById('countStacks')?.addEventListener('click',()=>{const n=Math.max(0,Math.floor(Number(document.getElementById('itemCount').value)||0)),s=Math.floor(n/64),r=n%64,ch=Math.ceil(n/27);document.getElementById('stackResult').textContent=s+' stacks + '+r+' objetos · '+ch+' espacios de inventario';});
document.getElementById('calcDistance')?.addEventListener('click',()=>{const v=id=>Number(document.getElementById(id).value)||0,d=Math.hypot(v('x2')-v('x1'),v('z2')-v('z1'));document.getElementById('distanceResult').textContent=d.toFixed(1)+' bloques de distancia horizontal';});
document.getElementById('calcTime')?.addEventListener('click',()=>{const mins=Math.max(0,Math.floor(Number(document.getElementById('mcDays').value)||0))*20,h=Math.floor(mins/60),m=mins%60;document.getElementById('timeResult').textContent=(h?h+' h ':'')+m+' min';});


let installPrompt = null;
const installButton = document.getElementById('installApp');
window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault();
  installPrompt = event;
  if (installButton) installButton.hidden = false;
});
installButton?.addEventListener('click', async () => {
  if (!installPrompt) return;
  installPrompt.prompt();
  await installPrompt.userChoice;
  installPrompt = null;
  installButton.hidden = true;
});
window.addEventListener('appinstalled', () => {
  if (installButton) installButton.hidden = true;
});
