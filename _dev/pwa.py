import re,shutil,os
out='/home/claude/subha-app';os.makedirs(out+'/bg',exist_ok=True)
for f in os.listdir('/home/claude/bg'):shutil.copy('/home/claude/bg/'+f,out+'/bg/'+f)
h=open('/home/claude/subha.html').read()
h=h.replace('<title>سبحة المسلم الجامعة</title>','<title>سبحة المسلم الجامعة</title>\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="icon" href="icon-192.png">\n<meta name="apple-mobile-web-app-title" content="سبحة المسلم الجامعة">\n<meta name="apple-mobile-web-app-status-bar-style" content="default">',1)
a='<div class="hbtns">';assert a in h
h=h.replace(a,a+'<button class="bgBtn" id="shareBtn" hidden><svg viewBox="0 0 24 24"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>مشاركة</button>',1)
SNIP=r'''
/* ===== offline app + sharing (hosted version) ===== */
if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost')){const had=!!navigator.serviceWorker.controller;let rl=false,pend=false;const go=()=>{const a=document.getElementById('qAud');if(a&&!a.paused){pend=true;return}const c=navigator.serviceWorker.controller,doIt=()=>{if(rl)return;rl=true;location.reload()};if(!c){doIt();return}try{const ch=new MessageChannel();ch.port1.onmessage=e=>{if(e.data!=='subha-'+(window.APP_VERSION||''))doIt()};let got=false;ch.port1.addEventListener('message',()=>{got=true});c.postMessage('ver',[ch.port2]);setTimeout(()=>{if(!got)doIt()},2000)}catch(x){doIt()}};navigator.serviceWorker.register('sw.js').then(r=>{document.addEventListener('visibilitychange',()=>{if(document.hidden)return;if(pend&&!rl){go();return}r.update().catch(()=>{})})}).catch(()=>{});navigator.serviceWorker.addEventListener('controllerchange',()=>{if(!had||rl)return;go()})}
{const sb=$('shareBtn');if(location.protocol==='https:'){sb.hidden=false;
  sb.onclick=async()=>{const url=location.origin+location.pathname;
    try{if(navigator.share){await navigator.share({title:'سبحة المسلم الجامعة',text:'تطبيق سبحة المسلم الجامعة — أذكار وقبلة ومواقيت، يعمل بدون إنترنت',url});return}}catch(e){if(e&&e.name==='AbortError')return}
    try{await navigator.clipboard.writeText(url);ask('تم نسخ رابط التطبيق ✓ أرسله لمن تحب',()=>{})}catch(e){ask('رابط التطبيق: '+url,()=>{})}}}}
'''
h=h.replace('\nrender();\n','\nrender();\n'+SNIP,1)
h=h.replace("صور إضافية من جوالك (قد لا تعمل داخل تطبيق Claude):","صور إضافية من جوالك:")
open(out+'/index.html','w').write(h)
sw=open(out+'/sw.js').read()
ver=re.search(r"var APP_VERSION='([^']+)'",h).group(1)
sw=re.sub(r"const C='subha-[^']+';","const C='subha-"+ver+"';",sw)
sw=sw.replace("'./apple-touch-icon.png'];","'./apple-touch-icon.png','./bg/haram.jpg','./bg/nabawi.jpg','./bg/aqsa.jpg','./bg/nabawi2.jpg','./bg/aqsa2.jpg'];")
open(out+'/sw.js','w').write(sw)
open('/tmp/a.js','w').write(re.findall(r'<script>(.*?)</script>',h,re.S)[-1])
import zipfile
z=zipfile.ZipFile('/home/claude/subha-app.zip','w',zipfile.ZIP_DEFLATED)
for root,_,fs in os.walk(out):
  for f in sorted(fs):
    fp=os.path.join(root,f);z.write(fp,os.path.relpath(fp,'/home/claude'))
z.close()
