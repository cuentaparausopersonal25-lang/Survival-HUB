if ('serviceWorker' in navigator) { window.addEventListener('load', () => navigator.serviceWorker.register('/service-worker.js').catch(()=>{})); }
const d=document.getElementById('startDate'); if(d && !d.value) d.value=new Date().toISOString().slice(0,10);
