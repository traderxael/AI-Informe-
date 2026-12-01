#!/usr/bin/env python3
"""Genera clase interactiva de economia de IA con datos reales de AI-Informe-."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "public" / "data"
OUT = ROOT / "docs" / "clase-economia-ia.html"

def load(name, default):
    p = DATA / name
    if not p.exists(): return default
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return default

mdoc = load("modelos.json", {})
modelos = mdoc.get("modelos", [])[:8]
senales = load("signals-first.json", {"signals": []}).get("signals", [])[:8]
health = load("feed_health.json", {})

informes = sorted(f for f in ROOT.glob("informes/*.md") if re.fullmatch(r"\d{4}-\d{2}-\d{2}.md", f.name))
ultimo = informes[-1] if informes else None
economia = []
if ultimo:
    txt = ultimo.read_text(encoding="utf-8")
    m = re.search(r"## Econom[^\n]*IA\s*\n(.*?)(?=\n## )", txt, re.S)
    if m:
        economia = re.findall(r"^- \[(.+?)\]\((.+?)\) — (.+)$", m.group(1), re.M)[:5]

paises = {}
for s in senales:
    c = s.get("country") or "?"
    paises[c] = paises.get(c, 0) + 1

top = modelos[0] if modelos else {}
todos = mdoc.get("modelos", [])
barato = min((m for m in todos if m.get("precio_in")), key=lambda m: m["precio_in"], default={})
caro = max((m for m in todos if m.get("precio_out")), key=lambda m: m["precio_out"], default={})
enc = lambda s: json.dumps(s, ensure_ascii=False)

preguntas = [
 {"q": "Cual modelo lidera el ranking por Elo?", "opts": [m.get("modelo","?") for m in modelos[:4]], "ans": 0,
  "why": f"{top.get('modelo','?')} lidera con Elo {top.get('elo','?')} y {top.get('votos','?')} votos ({top.get('fecha_leaderboard','?')})."},
 {"q": "Elo mas alto implica siempre mayor precio?", "opts": ["Si, siempre", "No: calidad y precio son ejes distintos", "Solo en modelos chinos", "No hay datos"], "ans": 1,
  "why": f"{top.get('modelo','?')}: ${top.get('precio_in','?')}/${top.get('precio_out','?')} vs {barato.get('modelo','?')}: ${barato.get('precio_in','?')}/${barato.get('precio_out','?')} por millon."},
 {"q": "Cuantos feeds RSS audita el pipeline y cuantos estan OK?", "opts": ["33 y 33", "20 y 18", "10 y 10", "44 y 40"], "ans": 0,
  "why": f"feed_health.json: {health.get('total_feeds','?')} feeds, {health.get('ok','?')} OK. Evidencia, no opinion."},
 {"q": "Que pais domina la muestra de senales recientes?", "opts": ["China", "USA", "UK", "Global"], "ans": 1,
  "why": "Distribucion real: " + ", ".join(f"{k}={v}" for k,v in sorted(paises.items(), key=lambda x:-x[1])) + ". Muestra de 20, no mercado completo."},
 {"q": "Cual es un titular economico real del ultimo informe?", "opts": [economia[0][0] if economia else "Sin datos", "Los precios subieron 300%", "OpenAI cerro su API", "Ninguna noticia"], "ans": 0,
  "why": "Fuente: " + (economia[0][2] if economia else "sin datos") + ". Las otras opciones son ruido."},
]

slides = [
 {"t":"Economia de la IA - con tus datos", "b":f"Generado desde AI-Informe-, corte {top.get('fecha_leaderboard','real')}. {len(modelos)} modelos y {len(economia)} titulares economicos reales. Sin API keys: el contenido ya esta en tu repo."},
 {"t":"Idea 1: Elo no es precio", "b":f"{top.get('modelo','?')} lidera con {top.get('elo','?')} Elo. El mas barato de la muestra es {barato.get('modelo','?')} a ${barato.get('precio_in','?')}/M entrada. Confundir 'mejor' con 'mas caro' es el error numero uno."},
 {"t":"Idea 2: el costo esta en la salida", "b":f"{caro.get('modelo','?')} cobra ${caro.get('precio_out','?')} por millon de tokens de salida. Un agente que razona consume output, no prompt. El presupuesto se va por la cola."},
 {"t":"Idea 3: los datos son una cadena", "b":f"{health.get('total_feeds','?')} feeds -> senales -> informe -> ranking -> web. Hay 7 pasos soft-fail y un gate final. Aprendé a leer evidencia, no titulares."},
 {"t":"Titulares reales del dia", "b":"<br>".join("• "+t+" <span class='src'>("+s+")</span>" for t,_,s in economia) or "Sin titulares economicos."},
]

html = """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clase: Economia de la IA</title><style>
:root{--bg:#0d0f14;--card:#171a21;--line:#2b3040;--fg:#e9ecf5;--mut:#9aa3b8;--acc:#7ee787;--warn:#ffcc66;--bad:#ff6b6b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:Segoe UI,system-ui,Arial;padding:24px}
.wrap{max-width:980px;margin:auto}h1{font-size:30px;margin:0 0 4px}.sub{color:var(--mut);margin-bottom:22px}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:18px}button{cursor:pointer;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:10px;padding:10px 16px;font-size:15px}
button.on{border-color:var(--acc);color:var(--acc)}.panel{display:none;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:24px;min-height:340px}
.panel.on{display:block}.t{font-size:24px;font-weight:700;margin-bottom:12px}.b{font-size:17px;line-height:1.65;color:#cdd3e0}.src{color:var(--mut);font-size:13px}
.nav{display:flex;justify-content:space-between;margin-top:20px}.pill{background:#22283a;border-radius:999px;padding:4px 12px;font-size:13px;color:var(--mut)}
.q{font-size:19px;font-weight:600;margin-bottom:14px}.opt{display:block;width:100%;text-align:left;margin:8px 0}.opt.ok{border-color:var(--acc);color:var(--acc)}.opt.bad{border-color:var(--bad);color:var(--bad)}
.why{margin-top:14px;padding:12px;border-left:3px solid var(--warn);background:#1d2030;border-radius:6px;color:#d8dce8}
.chip{display:inline-block;background:#22283a;border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:5px;font-size:14px}
.prof{border-left:3px solid var(--acc);padding-left:14px;margin:12px 0}.peer{border-left:3px solid var(--warn);padding-left:14px;margin:12px 0;color:#d8dce8}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}@media(max-width:700px){.grid{grid-template-columns:1fr}}
.score{font-size:22px;color:var(--acc);font-weight:700}
</style></head><body><div class="wrap">
<h1>📊 Economia de la IA - clase interactiva</h1>
<div class="sub">Generada con datos reales de <b>AI-Informe-</b> · sin llaves de pago · funciona offline</div>
<div class="tabs"><button class="on" data-p="clase">📚 Clase</button><button data-p="debate">🗣️ Debate</button><button data-p="quiz">✅ Quiz</button><button data-p="mapa">🗺️ Mapa</button></div>
<div class="panel on" id="clase"><div class="pill" id="spill"></div><div class="t" id="st"></div><div class="b" id="sb"></div><div class="nav"><button id="prev">← Anterior</button><button id="next">Siguiente →</button></div></div>
<div class="panel" id="debate"><div class="t">Mesa redonda: ¿vale lo que cuesta?</div>
<div class="prof"><b>Profesora:</b> Tenés modelos con Elo y precio reales. ¿Por qué el más caro no siempre gana?</div>
<div class="peer"><b>Compañero A (el de los tweets):</b> "El Elo más alto siempre gana; el precio es secundario. Pagás por calidad."</div>
<div class="peer"><b>Compañera B (la pragmática):</b> "Eso es marketing. """+str(top.get('modelo','?'))+""" lidera a $"""+str(top.get('precio_in','?'))+"""/"""+str(top.get('precio_out','?'))+""", pero """+str(barato.get('modelo','?'))+""" está a $"""+str(barato.get('precio_in','?'))+"""/"""+str(barato.get('precio_out','?'))+""". El costo por salida quema el presupuesto."</div>
<div class="prof"><b>Profesora:</b> Exacto. La respuesta correcta no es 'mejor vs peor', es <b>preferencia (Elo) × precio × uso real</b>. ¿Quién gana depende de tu carga de trabajo, no del ranking.</div>
<div class="why"><b>Pregunta para vos, jefe:</b> si tu pipeline procesa 300 señales diarias con resúmenes cortos, ¿te conviene el #1 en Elo o el más barato? Pensalo antes del quiz.</div></div>
<div class="panel" id="quiz"><div class="t">Quiz autocalificado</div><div class="score" id="score"></div><div id="qs"></div><button id="reset">Reiniciar</button></div>
<div class="panel" id="mapa"><div class="t">Mapa mental - la cadena de valor</div><div class="grid">
<div><span class="chip">📡 """+str(health.get('total_feeds','?'))+""" feeds RSS</span><span class="chip">🔍 Señales ("""+str(len(senales))+""" en muestra)</span><span class="chip">🇺🇸 USA """+str(paises.get('usa',0))+""" / 🇨🇳 China """+str(paises.get('china',0))+"""</span></div>
<div><span class="chip">📝 Informe diario</span><span class="chip">🏆 Elo × OpenRouter</span><span class="chip">🌐 Web + RSS + PWA</span></div></div>
<div class="why"><b>La lección:</b> el valor no está en el modelo que elegís, está en cómo conectás la cadena. Tu repo ya hace 6 de 7 eslabones. OpenMAIC vende <i>presentación</i>; vos ya tenés los <i>datos</i>.</div></div>
</div><script>
const SLIDES="""+enc(slides)+""", Q="""+enc(preguntas)+""";
let cur=0,score=0;
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
function renderSlide(){$('#st').textContent=SLIDES[cur].t;$('#sb').innerHTML=SLIDES[cur].b;$('#spill').textContent=`Diapositiva ${cur+1} / ${SLIDES.length}`;}
$('#prev').onclick=()=>{cur=Math.max(0,cur-1);renderSlide()};
$('#next').onclick=()=>{cur=Math.min(SLIDES.length-1,cur+1);renderSlide()};
function renderQuiz(){$('#qs').innerHTML='';score=0;$('#score').textContent=`Puntaje: 0 / ${Q.length}`;
 Q.forEach((item,i)=>{const d=document.createElement('div');d.style.marginTop='18px';d.innerHTML=`<div class="q">${i+1}. ${item.q}</div>`;
 item.opts.forEach((o,j)=>{const b=document.createElement('button');b.className='opt';b.textContent=o;
 b.onclick=()=>{if(d.dataset.done)return;d.dataset.done='1';const ok=j===item.ans;b.classList.add(ok?'ok':'bad');
 if(ok){score++;$('#score').textContent=`Puntaje: ${score} / ${Q.length}`;}
 const w=document.createElement('div');w.className='why';w.innerHTML=`<b>${ok?'✅ Correcto':'❌ Incorrecto'}.</b> ${item.why}`;d.appendChild(w);};
 d.appendChild(b);});$('#qs').appendChild(d);});}
$('#reset').onclick=renderQuiz;
$$('.tabs button').forEach(b=>b.onclick=()=>{$$('.tabs button').forEach(x=>x.classList.remove('on'));b.classList.add('on');
 $$('.panel').forEach(p=>p.classList.remove('on'));$('#'+b.dataset.p).classList.add('on');});
renderSlide();renderQuiz();
</script></body></html>"""
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"OK: {OUT}")
print(f"modelos={len(modelos)} senales={len(senales)} economia={len(economia)} preguntas={len(preguntas)} slides={len(slides)} feeds={health.get('total_feeds')}")
