#!/usr/bin/env python3
"""Automated test cases for the Grockers website (Playwright + Chromium).
Run from the website folder:  python3 tools/run_tests.py   -> prints a result table and writes tests_result.json"""
import http.server, threading, socketserver, os, json, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(ROOT)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',8766),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE='http://127.0.0.1:8766/'
results=[]; console=[]
def rec(tid,cat,page,desc,expected,actual,ok): results.append(dict(id=tid,cat=cat,page=page,desc=desc,expected=expected,actual=actual,ok=bool(ok)))
def err(page,tid,msgs): 
    for m in msgs: console.append((tid,m))

def newpage(b,w=1280,h=800,mobile=False):
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile)
    p=ctx.new_page(); errs=[]
    p.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    p.on('pageerror',lambda e: errs.append(str(e)))
    return ctx,p,errs
def txt(p,sel): return p.locator(sel).inner_text().strip()

def contact_fill(p,name,email,msg):
    p.fill('#name',name); p.fill('#email',email); p.fill('#message',msg)

with sync_playwright() as pw:
    b=pw.chromium.launch()
    # ---------- CONTACT ----------
    ctx,p,e=newpage(b); p.goto(BASE+'contact.html')
    contact_fill(p,'Ali Khan','ali@example.com','I would like to ask about delivery.'); p.click('#contactForm button[type=submit]')
    s=txt(p,'#formMsg'); rec('T01','Normal','Contact','Valid name, e-mail and 34-character message','Success message shown, form cleared',s, 'Thank you' in s and p.input_value('#name')==''); err('contact','T01',e); ctx.close()

    ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); p.click('#contactForm button[type=submit]')
    a=[txt(p,'#name-error'),txt(p,'#email-error'),txt(p,'#message-error')]
    rec('T02','Error','Contact','Submit with all fields empty','Three error messages, focus on first field',' | '.join(x[:95] for x in a), all(a) and p.evaluate('document.activeElement.id')=='name'); ctx.close()

    ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); contact_fill(p,'Ali Khan','ali@','Hello, this is a test message.'); p.click('#contactForm button[type=submit]')
    a=txt(p,'#email-error'); rec('T03','Error','Contact','E-mail "ali@" (no domain)','E-mail error message',a, 'valid e-mail' in a); ctx.close()

    for tid,n,exp in [('T04',9,False),('T05',10,True),('T06',500,True)]:
        ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); contact_fill(p,'Ali Khan','ali@example.com','x'*n); p.click('#contactForm button[type=submit]')
        a=txt(p,'#message-error'); sent='Thank you' in txt(p,'#formMsg')
        rec(tid,'Boundary','Contact','Message of %d characters (allowed 10-500)'%n,'Accepted' if exp else 'Rejected with message',('Accepted' if sent else 'Rejected: '+a[:95]), sent==exp); ctx.close()
    for tid,name,exp in [('T08','A',False),('T09','Al',True),('T10','N'*50,True)]:
        ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); contact_fill(p,name,'ali@example.com','A valid message here.'); p.click('#contactForm button[type=submit]')
        sent='Thank you' in txt(p,'#formMsg'); a=txt(p,'#name-error')
        rec(tid,'Boundary','Contact','Name of %d character(s) (allowed 2-50)'%len(name),'Accepted' if exp else 'Rejected with message',('Accepted' if sent else 'Rejected: '+a[:95]),sent==exp); ctx.close()

    # typing past the limit: the browser (maxlength) stops it
    ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); contact_fill(p,'N'*51,'ali@example.com','x'*501)
    ml=len(p.input_value('#message')); nl=len(p.input_value('#name')); cnt=txt(p,'#message-count')
    rec('T07','Boundary','Contact','Type 501 characters in the message and 51 in the name','Input stops at the limit: 500 and 50 characters','message %d, name %d; counter "%s"'%(ml,nl,cnt),ml==500 and nl==50 and cnt.startswith('500')); ctx.close()
    # JavaScript rule when maxlength is bypassed (e.g. edited in DevTools)
    ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); contact_fill(p,'Ali Khan','ali@example.com','Valid message text.')
    p.evaluate("document.getElementById('message').value='x'.repeat(501); document.getElementById('name').value='N'.repeat(51)")
    p.click('#contactForm button[type=submit]'); a=txt(p,'#message-error'); a2=txt(p,'#name-error')
    rec('T11','Boundary','Contact','Force 501-character message and 51-character name through DevTools (maxlength bypassed)','JavaScript rejects both with messages',a[:95]+' | '+a2[:95],'too long' in a and 'at most 50' in a2); ctx.close()
    ctx,p,e=newpage(b); p.goto(BASE+'contact.html'); contact_fill(p,'Ali123','ali@example.com','A valid message here.'); p.click('#contactForm button[type=submit]')
    a=txt(p,'#name-error'); rec('T12','Error','Contact','Name containing digits "Ali123"','Name error message',a[:95],'letters' in a); ctx.close()

    # ---------- SIGN UP / LOGIN ----------
    def signup(p,name='Sara Ahmed',email='sara@example.com',phone='0300-1234567',pw='Fresh2026',pw2=None):
        p.fill('#fullname',name); p.fill('#email',email); p.fill('#phone',phone); p.fill('#password',pw); p.fill('#confirm-password',pw2 if pw2 is not None else pw); p.click('#signupForm button[type=submit]')
    ctx,p,e=newpage(b); p.goto(BASE+'signup.html'); signup(p); p.wait_for_timeout(300)
    users=p.evaluate("JSON.parse(localStorage.getItem('grockers_users')||'[]')"); s=txt(p,'#formMsg')
    ok='Account created' in s and len(users)==1 and 'Fresh2026' not in json.dumps(users) and users[0]['password'].startswith(('sha256:','simple:'))
    rec('T13','Normal','Sign-Up','Valid registration','Account saved, password stored as hash (not plain text)',s[:95]+'; stored: '+(users[0]['password'][:14]+'...' if users else 'none'),ok); err('signup','T13',e)
    # login normal in same context
    p.goto(BASE+'login.html'); p.fill('#email','sara@example.com'); p.fill('#password','Fresh2026'); p.click('#loginForm button[type=submit]'); p.wait_for_url('**/index.html'); 
    lo=p.locator('.login-btn').inner_text().strip(); rec('T14','Normal','Login','Log in with the registered account','Redirect to Home; nav link changes to Logout',p.url.split('/')[-1]+'; nav: '+lo,lo=='Logout')
    p.click('.login-btn'); p.wait_for_load_state(); lo2=p.locator('.login-btn').inner_text().strip(); rec('T15','Normal','Login','Click Logout','Nav link returns to Login',lo2,lo2=='Login')
    p.goto(BASE+'login.html'); p.fill('#email','sara@example.com'); p.fill('#password','WrongPass1'); p.click('#loginForm button[type=submit]'); p.wait_for_timeout(300)
    m=txt(p,'#formMsg'); rec('T16','Error','Login','Correct e-mail, wrong password','"Wrong email or password" message, stay on login page',m[:95],'Wrong email' in m and 'login.html' in p.url)
    p.goto(BASE+'login.html'); p.click('#loginForm button[type=submit]'); a=txt(p,'#email-error')+' | '+txt(p,'#password-error')
    rec('T17','Error','Login','Submit empty login form','Messages for e-mail and password',a[:95],'e-mail' in a and 'password' in a)
    p.goto(BASE+'signup.html'); signup(p); p.wait_for_timeout(200); a=txt(p,'#email-error')
    rec('T18','Error','Sign-Up','Register the same e-mail twice','"already registered" message',a[:95],'already registered' in a); ctx.close()
    for tid,kw,desc,exp,sel,key in [
        ('T19',dict(pw='Abc1234',pw2='Abc1234'),'Password of 7 characters (minimum 8)','at least 8','#password-error','at least 8'),
        ('T20',dict(pw='Abcdefgh',pw2='Abcdefgh'),'Password with letters only','one letter and one number','#password-error','number'),
        ('T21',dict(pw='Fresh2026',pw2='Fresh2027'),'Confirmation differs from password','do not match','#confirm-password-error','do not match'),
        ('T22',dict(phone='12345'),'Phone number "12345"','Pakistani mobile message','#phone-error','Pakistani')]:
        ctx,p,e=newpage(b); p.goto(BASE+'signup.html'); signup(p,**kw); a=txt(p,sel)
        rec(tid,'Error' if tid!='T19' else 'Boundary','Sign-Up',desc,'Error: '+exp,a[:95],key in a); ctx.close()
    ctx,p,e=newpage(b); p.goto(BASE+'signup.html'); signup(p,pw='Abcdefg1',pw2='Abcdefg1'); p.wait_for_timeout(300)
    rec('T23','Boundary','Sign-Up','Password of exactly 8 characters with letter and number','Accepted','Account created' in txt(p,'#formMsg') and 'Accepted' or txt(p,'#password-error'),'Account created' in txt(p,'#formMsg')); ctx.close()

    # ---------- CART ----------
    ctx,p,e=newpage(b); p.goto(BASE+'index.html'); p.locator('.product-card .btn-primary').first.click()
    badge=txt(p,'#cart-count'); cart=p.evaluate("JSON.parse(localStorage.getItem('grockers_cart'))")
    rec('T24','Normal','Home','Add "Fresh Red Apples" (sale Rs. 190, old Rs. 240) to cart','Badge 1; saved price is the sale price 190','badge '+badge+'; price '+str(cart[0]['price']),badge=='1' and cart[0]['price']==190)
    p.goto(BASE+'products.html'); 
    p.locator('.product-card .btn-primary').first.click(); badge2=txt(p,'#cart-count')
    rec('T25','Normal','Products','Add the same product again','Quantity becomes 2 (one cart line), badge 2','badge '+badge2,badge2=='2')
    p.goto(BASE+'cart.html'); rows=p.locator('#cart-root tbody tr').count(); tot=txt(p,'#sum-total')
    rec('T26','Normal','Cart','Open cart with 2 apples (Rs. 190 each) and standard delivery','1 row; total Rs. 530 (380 + 150 delivery)','%d row; %s'%(rows,tot),rows==1 and tot=='Rs. 530')
    p.click('button[aria-label^="Increase"]'); t2=txt(p,'#sum-total'); p.click('button[aria-label^="Decrease"]'); p.click('button[aria-label^="Decrease"]'); q=p.locator('.qty-num').inner_text()
    rec('T27','Boundary','Cart','Increase to 3, then press decrease twice (minimum is 1)','Total Rs. 720 at qty 3; quantity stops at 1','total %s; final qty %s'%(t2,q),t2=='Rs. 720' and q=='1')
    p.select_option('#delivery','express'); te=txt(p,'#sum-total'); p.select_option('#delivery','pickup'); tp=txt(p,'#sum-total')
    rec('T28','Normal','Cart','Change delivery to Express, then Store pickup','Total 190+300=490, then 190+0=190','%s, then %s'%(te,tp),te=='Rs. 490' and tp=='Rs. 190')
    p.click('#confirm-order'); m=txt(p,'.cart-message'); rec('T29','Error','Cart','Confirm order while logged out','Asks the user to log in; cart is kept',m[:95],'log in' in m and p.evaluate("JSON.parse(localStorage.getItem('grockers_cart')).length")==1)
    p.evaluate("localStorage.setItem('grockers_currentUser','sara@example.com')"); p.goto(BASE+'cart.html'); p.click('#confirm-order'); m=txt(p,'.cart-message')
    rec('T30','Normal','Cart','Confirm order while logged in','Order number shown, cart emptied, badge 0',m[:95]+'; badge '+txt(p,'#cart-count'),'Order GK-' in m and txt(p,'#cart-count')=='0')
    p.goto(BASE+'products.html'); p.locator('.product-card .btn-primary').nth(1).click(); p.goto(BASE+'cart.html'); p.click('button:has-text("Remove")')
    rec('T31','Normal','Cart','Remove the only item','"Your cart is empty" message','empty' in txt(p,'#cart-root').lower() and 'Your cart is empty.' or txt(p,'#cart-root')[:95],'Your cart is empty' in txt(p,'#cart-root'))
    p.evaluate("localStorage.setItem('grockers_cart','not json{')"); p.goto(BASE+'cart.html')
    rec('T32','Error','Cart','Corrupted cart data in localStorage','Page still works and shows an empty cart','Your cart is empty' in txt(p,'#cart-root') and 'Empty cart shown' or 'Broken','Your cart is empty' in txt(p,'#cart-root')); err('cart','T24-32',e); ctx.close()

    # ---------- OTHER FEATURES ----------
    ctx,p,e=newpage(b); p.goto(BASE+'products.html?q=milk'); n=p.locator('.product-card:not([hidden])').count(); h=txt(p,'.showing')
    rec('T33','Normal','Products','Open products.html?q=milk (search from the nav bar)','Only products with "milk" in the name',h+' ('+str(n)+' cards)',n>=1 and all('milk' in t.lower() for t in p.locator('.product-card:not([hidden]) h3').all_inner_texts())); 
    p.goto(BASE+'products.html?q=zzzz'); rec('T34','Error','Products','Search for "zzzz" (no match)','"No products match" message','shown' if p.locator('#no-results').is_visible() else 'hidden',p.locator('#no-results').is_visible())
    p.goto(BASE+'products.html'); p.click('input[value="under-100"]'); prices=[float(x) for x in p.evaluate("Array.from(document.querySelectorAll('.product-card:not([hidden])')).map(c=>c._price)")]
    rec('T35','Boundary','Products','Price filter "Under Rs. 100"','Every visible product is below Rs. 100','%d products, max Rs. %g'%(len(prices),max(prices)),prices and max(prices)<100)
    p.goto(BASE+'gallery.html'); p.locator('.g-item .thumb').first.click(); op=p.evaluate("document.getElementById('lightbox').open"); c1=txt(p,'#lbCount'); p.keyboard.press('ArrowRight'); c2=txt(p,'#lbCount'); p.keyboard.press('Escape'); cl=p.evaluate("!document.getElementById('lightbox').open")
    rec('T36','Normal','Gallery','Open lightbox, press right arrow, press Escape','Opens, next image (count changes), closes','%s -> %s; closed=%s'%(c1,c2,cl),op and c1!=c2 and cl); err('misc','T33-36',e); ctx.close()
    # ---------- PHONE SIZE ----------
    ctx,p,e=newpage(b,360,780,True); p.goto(BASE+'index.html')
    ov=p.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'); vis=p.locator('.main-nav a').first.is_visible()
    p.click('.nav-toggle-btn'); p.wait_for_timeout(200); links=p.locator('.main-nav a').first.is_visible()
    rec('T37','Normal','Home (phone 360 px)','Open Home on a 360 px phone screen; tap the menu button','No sideways scrolling; menu hidden at first, shown after the tap','overflow %dpx; menu visible before=%s, after=%s'%(ov,vis,links),ov==0 and (not vis) and links)
    bad=[]
    for pg in ['index','about','products','services','gallery','contact','cart','login','signup']:
        p.goto(BASE+pg+'.html'); o=p.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
        if o: bad.append(pg)
    rec('T38','Boundary','All pages (phone 360 px)','Check horizontal overflow on all 9 pages at 360 px width','0 px overflow on every page','pages with overflow: '+(', '.join(bad) or 'none'),not bad)
    p.goto(BASE+'contact.html'); contact_fill(p,'Ali Khan','ali@example.com','Phone test message OK.'); p.tap('#contactForm button[type=submit]')
    rec('T39','Normal','Contact (phone 360 px)','Submit valid form with touch on a phone-size screen','Success message','Thank you' in txt(p,'#formMsg') and 'Success message shown' or 'failed','Thank you' in txt(p,'#formMsg')); err('phone','T37-39',e); ctx.close()
    b.close()
w=max(len(r['id']) for r in results)
passed=sum(r['ok'] for r in results)
for r in results: results.sort(key=lambda r:r['id'])
for r in results: print(('PASS' if r['ok'] else 'FAIL'),r['id'],r['cat'],'|',r['page'],'|',r['desc'],'=>',r['actual'])
print('\n%d of %d passed'%(passed,len(results)))
print('Console errors during tests:',console or 'none')
json.dump(dict(results=results,console=console),open('tests_result.json','w'),indent=1)
sys.exit(0 if passed==len(results) and not console else 1)
