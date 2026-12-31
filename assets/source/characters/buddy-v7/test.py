from playwright.sync_api import sync_playwright
import sys
p=sync_playwright().start()
b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--no-proxy-server','--disable-dev-shm-usage'])
t=b.new_page(viewport={'width':1320,'height':850})
t.on('pageerror',lambda e:print('ERR',str(e)[:160],e.stack[:300],flush=True))
t.on('console',lambda a:print(a.text[:250],flush=True))
resp=t.goto('http://127.0.0.1:8367/Buddy7.html'); print(resp.status,t.title(),flush=True)
t.wait_for_selector('#loading',state='detached',timeout=12000)
ev=t.evaluate
def snap(s):t.wait_for_timeout(420);t.screenshot(path=s+'.jpg',quality=93)
ev("auto=false;status()")
snap('home')
t.click('#closet');snap('fit')
t.click('#sets button:nth-child(2)');snap('fit2')
t.click('#edit');t.click('#gym');t.click('#live');snap('gym')
print(ev('''[G.parts.length,custom,planks.length,Object.keys(items).filter(k=>items[k].block||!route(pos,[items[k].x,items[k].y]).length)]'''))
b.close()
