import json,base64
def read(x):return open(x,encoding='utf-8').read()
M=json.loads(read('base/web.json'))
for k,f in [('home','Home_24x24'),('gym','Gym_36x24'),('assets','V6')]:
 v=json.loads(read('out/'+f+'.json'));M[k]=v.get('assets',v)
out=read('page.html').replace('</style>',read('kit.css')+'</style>').replace('<aside>','<aside>'+read('kit.html')).replace('</aside>','</div></aside>')
out=out.replace('<canvas id="play"','<canvas id="base" hidden width="1100" height="1100"></canvas><canvas id="play"').replace('<div id="pins">','<canvas id="guide" hidden width="1100" height="1100"></canvas><div id="pins">').replace('<div id="loading">','<div id="toast" hidden></div><div id="spin" hidden><button id="ccw">↶</button><button id="front">Mặt trước</button><button id="cw">↷</button></div><div id="loading">')
out=out.replace('/*ENGINE*/',read('room.js')+read('kit.js')+read('game.js')).replace('/*DRAW*/',read('render.js')).replace('/*DATA*/',json.dumps(M,ensure_ascii=False,separators=(',',':')))
# The offline demo stores the media once. Keep it available as the source
# for a rebuild, or supply individual replacement files in base/.
from pathlib import Path
import re
previous = read('out/Buddy7.html')
for name, marker in {
    'day.jpg': 'id="day"[^>]*?base64,',
    'night.jpg': 'id="night"[^>]*?base64,',
    'sleep.jpg': 'id="sleep"[^>]*?base64,',
    'radio.mp3': 'audio/mpeg;base64,',
    'motion.gz': "const buf=Uint8Array.from[(]atob[(]'",
    'models.gz': "const raw=Uint8Array.from[(]atob[(]'",
}.items():
    source = Path('models.gz') if name == 'models.gz' else Path('base', name)
    if source.is_file():
        data = base64.b64encode(source.read_bytes()).decode('ascii')
    else:
        data = re.search(marker + r'([A-Za-z0-9+/=]+)', previous)[1]
    out = out.replace('@@' + name + '@@', data)
Path('out/Buddy7.html').write_text(out, encoding='utf-8')
