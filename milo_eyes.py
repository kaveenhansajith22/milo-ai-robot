"""Milo's eyes. Run python milo_eyes.py [--demo] beside emotion_engine.py."""
import argparse
import json
import secrets
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from emotion_engine import EmotionEngine, EVENTS

PAGE = r"""<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Milo • Desktop pet</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f3e9;color:#242733;font-family:system-ui,sans-serif;display:grid;place-items:center;min-height:100svh}
main{width:min(92vw,760px);padding:24px 0}header,footer,.row{display:flex;align-items:center;justify-content:space-between;gap:10px}
h1{margin:0;font-size:36px;letter-spacing:-2px;font-weight:900}h1 span{color:#ed6132}
button{font:inherit;font-weight:650;color:inherit;background:transparent;border:1px solid #d6d2ca;border-radius:14px;padding:12px;cursor:pointer;transition:background .15s}
button:hover,button:focus-visible{background:#fff}button.on{background:#ffcb9c;border-color:#ee8e5c}
#face{display:block;width:100%;margin:18px 0;border:0;padding:0;border-radius:12% / 23%;overflow:hidden;box-shadow:0 7px 0 #353745,0 13px 24px #34271720;background:#101524}
svg{display:block;width:100%}#panel{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
#panel button{display:flex;align-items:center;gap:10px;font-size:14px}kbd{font:600 12px monospace;background:#fff9;border:1px solid #ded7ca;padding:4px 7px;border-radius:6px}
.row{margin:26px 0 16px}#mood{font-size:23px;letter-spacing:-.6px}#cue,footer{color:#60626b;font-size:14px}footer{margin-top:16px}
#battery,#full{font-size:13px;border-radius:30px;padding:9px 14px}#battery:before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;background:#249669;margin-right:8px}#battery.low:before{background:#ed6132}
body.full{background:#0e1221}body.full main{width:min(100vw,200vh);padding:0}body.full main>*:not(#face){display:none}body.full #face{margin:0;box-shadow:none;border-radius:0}
@media(max-width:590px){#panel{grid-template-columns:repeat(2,1fr)}#cue{text-align:right}footer{font-size:12px}}
</style>
<main>
<header><h1>milo<span>.</span></h1><button id="battery" title="Toggle simulated battery">Battery 100%</button></header>
<button id="face" aria-label="Pet Milo">
<svg viewBox="0 0 800 400" xmlns="http://www.w3.org/2000/svg">
<defs>
<radialGradient id="night"><stop stop-color="#1a2940"/><stop offset="1" stop-color="#0e1221"/></radialGradient>
<linearGradient id="light" x2="0" y2="1"><stop id="top" stop-color="#caffe9"/><stop id="bottom" offset="1" stop-color="#38dbff"/></linearGradient>
<filter id="halo" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="9"/></filter>
<radialGradient id="pink"><stop stop-color="#ff879e"/><stop offset="1" stop-color="#ff759b" stop-opacity="0"/></radialGradient>
</defs>
<rect width="800" height="400" fill="url(#night)"/>
<g id="head"><g id="glow" filter="url(#halo)" opacity=".46"></g><g id="eyes"></g><g id="extras"></g></g>
</svg></button>
<div class="row" aria-live="polite"><strong id="mood">Normal</strong><span id="cue">Blink gently</span></div>
<div id="panel"></div>
<footer><span id="tip">Click Milo to pet him</span><button id="full">Eyes only · F</button></footer>
</main>
<script>
const $=id=>document.getElementById(id), sin=Math.sin, pi=Math.PI;
const events=['hand','touch','clap','music','near','chat','impact','battery'];
const labels=['Hand','Head pat','Clap','Music','Come near','Chat','Impact','Battery'];
let mood='Normal',start=performance.now(),low=false,seq=0,seen=0,hoverTimer;
const colors={Angry:['#ffb597','#ff4955'],Dancing:['#ffe3ff','#ab76ff'],Shy:['#ffdbf1','#ff89b4'],Happy:['#fff5bd','#ffc04e'],Excited:['#fffbe1','#ffbb39'],Sad:['#bbeaff','#609fff'],Sleeping:['#a6bfe0','#6580af'],Sleepy:['#cabbff','#837be2']};
function show(s){
 if(s.mood!==mood){mood=s.mood;start=performance.now()}
 const [a,b]=colors[mood]||['#c2fff7','#29d6fd'];
 $('top').setAttribute('stop-color',a);$('bottom').setAttribute('stop-color',b);
 $('mood').textContent=mood;$('cue').textContent=s.cue;
 low=s.battery<=15;$('battery').classList.toggle('low',low);
 $('battery').textContent='Battery '+s.battery+'%';
 $('tip').textContent=s.demo?'Demo · 8 seconds per idle minute':'Click Milo to pet him';
 [...$('panel').children].forEach((el,i)=>el.classList.toggle('on',i===7?low:events[i]===s.event));
}
async function update(event=''){
 const n=++seq;
 try{
 const r=await fetch('state',event?{method:'POST',headers:{'X-Milo':'1'},body:event}:{});
 if(!r.ok)throw Error();const s=await r.json();if(n>seen){seen=n;show(s)}
 }catch{$('cue').textContent='Disconnected · restart the Python app'}
}
function act(event){clearTimeout(hoverTimer);update(event)}
labels.forEach((label,i)=>{let el=document.createElement('button');el.innerHTML='<kbd>'+(i+1)+'</kbd>'+label;el.onclick=()=>act(events[i]);$('panel').append(el)});
$('battery').onclick=()=>act('battery');$('face').onclick=()=>act('touch');
$('face').onpointerenter=e=>{if(performance.now()>1500&&e.pointerType==='mouse'&&mood==='Normal')hoverTimer=setTimeout(()=>act('hand'),350)};
$('face').onpointerleave=()=>clearTimeout(hoverTimer);
$('full').onclick=()=>document.body.classList.toggle('full');
onkeydown=e=>{if(e.repeat||e.ctrlKey||e.altKey||e.metaKey)return;
 if(events[+e.key-1])act(events[+e.key-1]);
 if(e.key.toLowerCase()==='f')$('full').click();
 if(e.key==='Escape')document.body.classList.remove('full')};
update();setInterval(()=>update(),80);
const ellipse=(x,y,w,h,c)=>`<ellipse cx="${x}" cy="${y}" rx="${w}" ry="${h}" fill="${c}"/>`;
const line=(d,w,c='url(#light)')=>`<path d="${d}" stroke="${c}" stroke-linecap="round" fill="none" stroke-width="${w}"/>`;
function star(x,y,r){return `<path transform="translate(${x} ${y}) scale(${r/20})" fill="#fff9d9" d="M0 -24 Q3 -3 20 0 Q3 3 0 24 Q-3 3 -20 0 Q-3 -3 0 -24"/>`}
function draw(now){
 const t=(now-start)/1000, m=mood, dance=m==='Dancing'||m==='Energetic', beat=sin(12*t);
 const slow=m==='Sleepy'||m==='Calm', closed=m==='Sleeping', happy=m==='Happy'||dance;
 let dx=dance?23*sin(t*6):m==='Curious'?23*sin(3*t):m==='Shy'?-16:m==='Angry'?3*sin(32*t)*Math.exp(-t):0;
 let dy=dance?-25*Math.abs(beat):m==='Happy'||m==='Excited'?-14*Math.abs(sin(t*8)):m==='Shy'||m==='Sad'?20:m==='Attentive'?-19:4*sin(t*2);
 let tilt=dance?6*sin(6*t):m==='Curious'?7*sin(3*t):m==='Shy'?-6:m==='Attentive'?5:0;
 const p=(t+1.1)%(slow?3.7:3.1),blink=1-Math.pow(Math.max(0,1-Math.abs(p-2)/(slow?.55:.115)),1.4);
 const scale=1-.08*Math.exp(-10*t)*Math.cos(t*21);
 $('head').setAttribute('transform',`translate(${400+dx} ${200+dy}) rotate(${tilt}) scale(${scale}) translate(-400 -200)`);
 let eyes='',extras='';
 for(const side of [-1,1]){
 const x=400+side*137,y=187+(m==='Curious'?side*12*sin(3*t):0);
 let h= m==='Surprised'?91:m==='Excited'?86:m==='Shy'?41:m==='Sleepy'?22+9*sin(t*2):m==='Calm'?46:m==='Sad'?51:72;
 let w=m==='Surprised'?84:m==='Excited'?72:55;
 h=Math.max(7,h*blink);
 let eye='';
 if(closed||happy||h<10){
 const curve=closed?25:happy?-99:0, base=happy?24:0;
 eye=line(`M-57 ${base} Q0 ${curve+base} 57 ${base}`,happy?31:15,colors[m]?.[1]||'#62eeff');
 }else{
 const slope=m==='Angry'?-side*25:m==='Sad'?side*20:0;
 eye=`<rect x="${-w}" y="${-h}" width="${2*w}" height="${2*h}" rx="${Math.min(w,h)*.91}" fill="url(#light)"/>`;
 if(m==='Angry'||m==='Sad')eye=`<g transform="rotate(${slope})"><path fill="url(#light)" d="M-55 -31 Q-55 -43 -43 -43 H43 Q55 -43 55 -31 V10 A55 55 0 0 1 -55 10Z" transform="scale(1 ${h/65})"/></g>`;
 else if(m==='Excited')eye+=star(0,0,Math.min(39,h*.75));
 else if(h>32)eye+=ellipse(-w*.34,-h*.48,11,13,'white')+ellipse(-w*.04,-h*.68,4,4,'white');
 }
 eyes+=`<g transform="translate(${x} ${y})">${eye}</g>`;
 if(['Shy','Happy','Excited'].includes(m))extras+=ellipse(x+side*49,270,57,24,'url(#pink)');
 if(m==='Sad')extras+=ellipse(x+side*43,259+27*(t%1),7,11,'#7adfff');
 if(m==='Excited'||m==='Surprised')extras+=star(x+side*112,97,15+6*sin(t*7));
 }
 if(closed||m==='Sleepy'||dance)for(let i=0;i<2;i++){
 let f=(t*.6+i*.5)%1;
 extras+=`<text x="${615+60*f}" y="${160-103*f}" font-family="sans-serif" font-size="${25+20*f}" font-weight="bold" opacity="${sin(pi*f)}" fill="#d6cdfd">${dance?'♪':'z'}</text>`}
 if(m==='Surprised')extras+=ellipse(400,250,12,16,'#befaff');
 else if(!closed)extras+=line('M378 246 Q400 '+(m==='Sad'||m==='Angry'?222:slow?250:274)+' 422 246',9,'#a9c9d8');
 $('eyes').innerHTML=eyes;$('glow').innerHTML=eyes;$('extras').innerHTML=extras;
 requestAnimationFrame(draw)
}
requestAnimationFrame(draw)
</script></html>"""


def run(demo):
    engine = EmotionEngine(demo=demo)
    # Slow down the eyes demo only. Keep reaction durations in real seconds.
    if demo:
        engine.speed = 60 / 8
    started = False
    lock = threading.Lock()
    route = "/" + secrets.token_hex(16) + "/"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, content, kind):
            data = content.encode()
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == route:
                self.reply(PAGE, "text/html")
            elif self.path == route + "state":
                self.snapshot()
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != route + "state" or self.headers.get("X-Milo") != "1":
                return self.send_error(403)
            size = self.headers.get("Content-Length", "")
            if not size.isdigit() or len(size) > 2 or int(size) > 16:
                return self.send_error(400)
            event = self.rfile.read(int(size)).decode("ascii", errors="replace")
            if event not in EVENTS and event != "battery":
                return self.send_error(400)
            self.snapshot(event)

        def snapshot(self, event=None):
            nonlocal started
            with lock:
                if not started:
                    engine.last_input = engine.clock()
                    started = True
                if event == "battery":
                    engine.set_battery(100 if engine.battery <= 15 else 10)
                elif event:
                    engine.react(event)
                result = engine.state()
                active = next((key for key, (r, _) in EVENTS.items()
                               if r.mood == result.mood), None)
                data = dict(mood=result.mood, cue=result.cue, battery=engine.battery,
                            event=active, demo=demo)
            self.reply(json.dumps(data), "application/json")

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}{route}"
        print("Open Milo at", url, flush=True)
        print("Press Ctrl+C here to stop Milo.", flush=True)
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Accelerate idle transitions")
    run(parser.parse_args().demo)
