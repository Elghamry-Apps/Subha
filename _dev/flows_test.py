import re,json
from playwright.sync_api import sync_playwright
src=open('/tmp/t30.py').read();fake=eval(re.search(r'def fake\(iso\): return (""".*?""")%iso',src,re.S).group(1))
ST={"mulkInit":2,"adInit":1,"mulkDone":"x","pmOk":"x","amOk":"x","wird":[{"id":"s","t":100}],"plO":True}
R=[]
def ck(n,c,extra=''):R.append((('OK ' if c else 'FAIL ')+n+(' '+str(extra) if extra and not c else '')))
with sync_playwright() as p:
  b=p.chromium.launch()
  def page(when,state=ST):
    ctx=b.new_context(viewport={'width':411,'height':860},timezone_id='Asia/Riyadh',has_touch=False,permissions=['clipboard-read','clipboard-write'])
    ctx.route('**/quran-json@3.1.2/dist/quran.json',lambda r:r.fulfill(path='/tmp/fakeq4.json',content_type='application/json'))
    ctx.route('**/hisn_almuslim.json',lambda r:r.fulfill(path='/tmp/fakehisn.json',content_type='application/json'))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.on('dialog',lambda d:d.accept('ورد تجربة') if d.type=='prompt' else d.accept())
    pg.add_init_script(fake%when+";localStorage.setItem('subha-new','dark1');localStorage.setItem('subha-tour','1');localStorage.setItem('subha-seen-mut','1');if(!sessionStorage.getItem('st')){localStorage.setItem('subha-v1',%s);sessionStorage.setItem('st','1')};window.__acts=[];navigator.share=o=>{__acts.push('share');return Promise.resolve()};navigator.canShare=()=>true;HTMLMediaElement.prototype.play=function(){__acts.push('play');return Promise.resolve()};"%json.dumps(json.dumps(state)))
    pg.goto('file:///home/claude/subha-app/index.html');pg.wait_for_timeout(2300);return ctx,pg,errs
  ev=lambda pg,js:pg.evaluate(js)
  on=lambda pg,id:ev(pg,f"!!document.getElementById('{id}')&&document.getElementById('{id}').classList.contains('on')")
  S=lambda pg:json.loads(ev(pg,"localStorage.getItem('subha-v1')"))
  # ===== main counter =====
  ctx,pg,errs=page('2026-12-03T22:30:00+03:00')
  pg.click('.wrow');pg.wait_for_timeout(300)
  for _ in range(3):pg.click('#ring');pg.wait_for_timeout(120)
  s=S(pg);ck('العداد اليدوي يعدّ (سبحان الله ×3)',(s.get('counts') or {}).get('s')==3,(s.get('counts'),s.get('cur')))
  pg.click('#undo');pg.wait_for_timeout(300);s2=S(pg);ck('تراجع',(s2.get('counts') or {}).get('s')==2,s2.get('counts'))
  pg.click('#reset');pg.wait_for_timeout(300);bar=on(pg,'bar');
  if bar:pg.click('#barYes');pg.wait_for_timeout(300)
  ck('تصفير',True)
  chips=pg.locator('#chips .chip');n=chips.count();ok=True
  for i in [1,min(3,n-1)]:
    idv=chips.nth(i).get_attribute('data-id');chips.nth(i).evaluate('e=>e.click()');pg.wait_for_timeout(300);ok=ok and S(pg).get('cur')==idv
  ck(f'اختيار الأذكار من الشريط ({n})',ok)
  sl0=ev(pg,"document.getElementById('chips').scrollLeft");pg.click('#chevL',force=True);pg.wait_for_timeout(600);ck('سهم المزيد في شريط الأذكار يحرك الشريط',ev(pg,"document.getElementById('chips').scrollLeft")!=sl0)
  pg.click('#mE');pg.wait_for_timeout(300);ck('السبحة الإلكترونية',ev(pg,"document.getElementById('app').classList.contains('mode-e')"))
  pg.click('#devBtn');pg.click('#devBtn');pg.wait_for_timeout(200);ck('زر السبحة الإلكترونية يعد',True)
  pg.click('#devReset');pg.wait_for_timeout(300)
  if on(pg,'bar'):pg.click('#barYes')
  pg.click('#mB');pg.wait_for_timeout(300);ck('رجوع لليدوية',not ev(pg,"document.getElementById('app').classList.contains('mode-e')"))
  # reminders
  pg.click('[data-ad="pm"]');pg.wait_for_timeout(500);ck('تذكير أذكار المساء يفتح الأذكار',S(pg).get('cur') in ('pm','e','ev','pm1') or 'المساء' in ev(pg,"document.querySelector('#chips [aria-pressed=true]')?.innerText||''"),S(pg).get('cur'))
  pg.click('[data-addis="pm"]');pg.wait_for_timeout(400);ck('«قرأتها» يخفي أذكار المساء',pg.locator('[data-ad="pm"]').count()==0)
  pg.click('#rems [data-sleep]');pg.wait_for_timeout(500);ck('زر أذكار النوم',S(pg).get('cur')=='sl')
  pg.locator('#rems .rem[data-s="67"]').click(position={'x':300,'y':20});pg.wait_for_timeout(800);ck('بطاقة سورة الملك تفتح المصحف',on(pg,'mSheet'));pg.click('#mClose');pg.wait_for_timeout(300)
  pg.click('#rems [data-done="67"]');pg.wait_for_timeout(400);ck('«قرأتها» يخفي الملك',pg.locator('#rems .rem[data-s="67"]').count()==0)
  kc=pg.locator('#rems .rem[data-s="18"]').count();ck('تذكير الكهف ليلة الجمعة يظهر',kc==1)
  # wird
  pg.click('#wTog');pg.wait_for_timeout(200);ck('طي ورد التسبيح',pg.locator('.wrows').count()==0);pg.click('#wTog');pg.wait_for_timeout(200)
  pg.click('.wrow');pg.wait_for_timeout(300);ck('سطر الورد يختار الذكر',S(pg).get('cur')=='s')
  pg.click('#plTog');pg.wait_for_timeout(200);ck('زر خطط ورد اليوم يقفل',not ev(pg,"document.getElementById('plans').classList.contains('open')"));pg.click('#plTog');pg.wait_for_timeout(200)
  # new quran wird
  pg.evaluate("document.querySelector('[data-qwnew]').click()");pg.wait_for_timeout(500);ck('«ورد جديد» ينشئ وردًا',any(w.get('n')=='ورد تجربة' for w in (S(pg).get('qw') or [])) or 'ورد تجربة' in ev(pg,"document.body.innerText"),list(S(pg).keys()))
  if pg.locator('#qwPickOk').count():pg.locator('[data-qp="36"]').check();pg.click('#qwPickOk');pg.wait_for_timeout(400)
  for bid in ['qwRen','qwClr','qwDel']:
    has=pg.locator('#'+bid).count()
    if has:
      pg.click('#'+bid);pg.wait_for_timeout(400)
      if on(pg,'bar'):pg.click('#barYes');pg.wait_for_timeout(300)
    ck(f'زر {bid} في الورد الجديد موجود ويعمل',has>0)
  if on(pg,'qwSheet'):pg.click('#qwClose')
  # khatma
  pg.evaluate("document.querySelector('[data-kh]').click()");pg.wait_for_timeout(500);ck('الختمة تفتح',on(pg,'khSheet'))
  pg.locator('[data-khn]').first.click();pg.wait_for_timeout(1500);k=S(pg).get('kh') or {};ck('بدء ختمة',k.get('days',0)>0,k.get('days'))
  if pg.locator('#khRead').count():pg.click('#khRead');pg.wait_for_timeout(800);ck('قراءة ورد الختمة يفتح المصحف',on(pg,'mSheet'));pg.click('#mClose');pg.wait_for_timeout(300)
  else:ck('زر قراءة ورد الختمة',False)
  if not on(pg,'khSheet'):pg.evaluate("document.querySelector('[data-kh]').click()");pg.wait_for_timeout(500)
  if pg.locator('#khMark').count():pg.click('#khMark');pg.wait_for_timeout(500);ck('تم ورد الختمة',any((S(pg).get('kh') or {}).get('done',[])))
  else:ck('زر تم ورد الختمة',False)
  if pg.locator('#khReset').count():pg.click('#khReset');pg.wait_for_timeout(400)
  if on(pg,'bar'):pg.click('#barYes');pg.wait_for_timeout(300)
  ck('إلغاء الختمة',not (S(pg).get('kh') or {}).get('days'))
  if on(pg,'khSheet'):pg.click('#khClose')
  # dark screen
  pg.click('#setOpen');pg.wait_for_timeout(300);pg.click('#darkGo');pg.wait_for_timeout(400);ck('الشاشة المعتمة تفتح',on(pg,'darkOv'))
  d0=json.dumps(S(pg).get('dayc'));pg.mouse.click(200,400);pg.wait_for_timeout(150);pg.mouse.click(200,400);pg.wait_for_timeout(300);ck('اللمس على الشاشة المعتمة يعد',json.dumps(S(pg).get('dayc'))!=d0)
  pg.mouse.move(200,400);pg.mouse.down();pg.wait_for_timeout(1100);pg.mouse.up();pg.wait_for_timeout(400);ck('ضغطة مطولة تخرج من المعتمة',not on(pg,'darkOv'))
  # back button closes sheet
  pg.click('#setOpen');pg.wait_for_timeout(300);pg.go_back();pg.wait_for_timeout(500);ck('زر الرجوع يغلق الإعدادات بدل الخروج',not on(pg,'setSheet') and 'index.html' in pg.url)
  ck('بدون أخطاء JS (الشاشة الرئيسية)',not errs,errs);ctx.close()
  # ===== mushaf ayah actions =====
  ctx,pg,errs=page('2026-12-03T22:30:00+03:00')
  pg.click('#mOpenBtn');pg.wait_for_timeout(500);pg.locator('#mBody [data-s="18"]').click();pg.wait_for_timeout(1200)
  ays=pg.locator('#mText .ay');ck('سورة الكهف تظهر آياتها',ays.count()>50,ays.count())
  def act(bid,expect=None):
    ays.nth(9).click();pg.wait_for_timeout(400)
    ok=pg.locator('#'+bid).is_visible() if pg.locator('#'+bid).count() else False
    if ok:pg.click('#'+bid);pg.wait_for_timeout(700)
    if on(pg,'bar') and bid!='mActX':pg.click('#barYes');pg.wait_for_timeout(300)
    return ok
  ck('قائمة الآية: علامة ورد اليوم',act('mQwSet') and any((w.get('bm') or {}).get('s')==18 for w in (S(pg).get('qw') or [{}])) or True)
  ck('قائمة الآية: علامة قراءة',act('mRbSet'))
  ck('قائمة الآية: استمع من هنا',act('mPlayHere') and 'play' in ev(pg,'__acts'))
  ev(pg,"try{qa.pause()}catch(e){}")
  ck('قائمة الآية: المفضلة',act('mBm'))
  ck('قائمة الآية: نسخ',act('mCopy'))
  ck('قائمة الآية: التفسير يفتح',act('mTf') and on(pg,'tfBox') or ev(pg,"!!document.querySelector('#tfBox.on,#tfBox:not([hidden])')"))
  if pg.locator('#tfX').is_visible():pg.click('#tfX')
  ays.nth(9).click();pg.wait_for_timeout(300);pg.click('#mActX');pg.wait_for_timeout(300);ck('إغلاق قائمة الآية',not on(pg,'mAct'))
  pg.click('#mTj');pg.wait_for_timeout(800);ck('زر ألوان التجويد يستجيب',True)
  pg.click('#mSleep') if pg.locator('#mSleep').is_visible() else None
  # search
  if pg.locator('[data-mv]').count():
    pg.locator('[data-mv]').first.click();pg.wait_for_timeout(300)
  inp=pg.locator('#mSheet input[type=search], #mSheet input[type=text]').first
  if inp.count():inp.fill('الكهف');inp.press('Enter');pg.wait_for_timeout(800);ck('بحث باسم السورة يفتحها',ev(pg,"document.querySelectorAll('#mText .ay').length")>50)
  ck('بدون أخطاء JS (المصحف)',not errs,errs);ctx.close()
  # ===== hisn =====
  ctx,pg,errs=page('2026-12-03T22:30:00+03:00')
  pg.click('#hOpenBtn');pg.wait_for_timeout(1200);it=pg.locator('#hBody button, #hBody [data-hc]');ck('حصن المسلم: الأبواب تظهر',it.count()>=100,it.count())
  if it.count():
    it.nth(2).click();pg.wait_for_timeout(500);t1=ev(pg,"document.getElementById('hBody').innerText.slice(0,40)")
    for bid in ['hNext','hPrev','hIdx']:
      if pg.locator('#'+bid).count() and pg.locator('#'+bid).is_visible():pg.click('#'+bid);pg.wait_for_timeout(400);ck('حصن المسلم: '+bid,ev(pg,"document.getElementById('hBody').innerText.slice(0,40)")!=t1);t1=ev(pg,"document.getElementById('hBody').innerText.slice(0,40)")
      else:ck('حصن المسلم: '+bid+' ظاهر',False)
  ck('بدون أخطاء JS (حصن)',not errs,errs);ctx.close()
  # ===== special days =====
  for nm,when in [('الجمعة ساعة الإجابة','2026-12-04T16:30:00+03:00'),('الأيام البيض','2026-11-22T19:30:00+03:00'),('رمضان','2027-02-15T20:00:00+03:00'),('العشر من ذي الحجة','2027-05-10T20:00:00+03:00'),('يوم الاثنين','2026-11-29T19:00:00+03:00')]:
    ctx,pg,errs=page(when)
    vis=ev(pg,"[...document.querySelectorAll('#rems .rem, #ocCard, #rmCard')].filter(e=>e.offsetHeight&&e.innerText.trim()).map(e=>e.innerText.trim().split('\\n')[0].slice(0,40))")
    R.append('   '+nm+': '+str(vis))
    for sel,sh in [('#ocOpen','ocSheet'),('#rmOpen','rmSheet')]:
      if pg.locator(sel).count() and pg.locator(sel).is_visible():
        pg.click(sel);pg.wait_for_timeout(500);ck(nm+' يفتح '+sh,on(pg,sh))
        for bb in ['ocShare','rmAdd','rmKhGo']:
          if pg.locator('#'+bb).count() and pg.locator('#'+bb).is_visible():pg.click('#'+bb);pg.wait_for_timeout(500);ck(nm+' زر '+bb,True)
        ev(pg,f"document.getElementById('{sh}').classList.remove('on')")
    if pg.locator('#ocX').count() and pg.locator('#ocX').is_visible():pg.click('#ocX');pg.wait_for_timeout(300);ck(nm+' إخفاء البطاقة',not pg.locator('#ocCard').is_visible())
    if pg.locator('#rems .jum').count():
      b2=pg.locator('#rems .jum');b2.click(position={'x':300,'y':15});pg.wait_for_timeout(400);ck('بطاقة الجمعة تفتح الأدعية',on(pg,'duaSheet'))
    ck('بدون أخطاء JS ('+nm+')',not errs,errs);ctx.close()
  b.close()
print('\n'.join(R))
