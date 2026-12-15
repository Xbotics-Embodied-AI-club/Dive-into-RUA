"""Optional Chromium test: pip install playwright; playwright install chromium."""
import subprocess,sys,time,urllib.request,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
p=subprocess.Popen([sys.executable,'-m','studio.server','--port','18765'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try: urllib.request.urlopen('http://127.0.0.1:18765/api/templates');break
        except OSError:time.sleep(.1)
    def post(path,body):
        req=urllib.request.Request('http://127.0.0.1:18765/api/'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'});return json.load(urllib.request.urlopen(req))
    assert post('run',{'slip':True})['success']
    r=post('robot/reset',{'slip':False});assert post('robot/skill',{'session':r['session'],'action':{'tool':'grasp','args':{'object_id':'red_1','slow':False}}})['ok']
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),args=['--no-sandbox'])
        page=b.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        if '--in-memory' in sys.argv:
            # Test DOM with a bridge to the live local HTTP API, without browser navigation.
            def bridge(path,options):
                req=urllib.request.Request('http://127.0.0.1:18765'+path,data=options.get('body','').encode() if options.get('method')=='POST' else None,headers=options.get('headers',{}))
                try:
                    with urllib.request.urlopen(req) as f:return {'ok':True,'data':json.load(f)}
                except urllib.error.HTTPError as e:return {'ok':False,'data':json.load(e)}
            page.expose_function('localApi',bridge)
            html=(root/'web/index.html').read_text();html=html.replace('<script>','<script>window.fetch=async(path,options={})=>{const r=await window.localApi(path,options);return {ok:r.ok,json:async()=>r.data}};</script><script>',1)
            page.set_content(html)
        else: page.goto('http://127.0.0.1:18765')
        page.wait_for_function("document.querySelectorAll('.node').length===9 && document.querySelector('#result').textContent==='RUNNING'")
        page.click('#validate');page.wait_for_function("document.querySelector('#message').textContent.includes('valid')")
        page.click('#run');page.wait_for_function("document.querySelector('#result').textContent==='SUCCESS'",timeout=30000)
        assert page.locator('#sorted').inner_text()=='4/4';assert page.locator('#retry').inner_text()=='1';assert not errors,errors
        page.screenshot(path=str(root/'docs/assets/studio.png'),full_page=True)
        page.select_option('#template','agent');page.click('#step');page.wait_for_function("document.querySelector('#steps').textContent==='1'")
        page.click('#run');page.wait_for_function("document.querySelector('#result').textContent==='SUCCESS'",timeout=30000)
        assert not errors,errors
        b.close()
    print('PASS: HTTP workflow, skill session, visual workflow run, agent loop, single step, fault recovery')
finally:p.terminate();p.wait(timeout=5)
