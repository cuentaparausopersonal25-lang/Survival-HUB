import os, sqlite3, uuid
from datetime import date, datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-cambia-esta-clave")
DB = os.environ.get("DATABASE_PATH", "survival_hub.db")

MODES = {
 "survival": ("Survival", "🌲", "Aventura, exploración y construcción."),
 "tecnico": ("Técnico", "⚙️", "Granjas, redstone y automatización."),
 "hardcore": ("Hardcore", "💀", "Una vida. Cada decisión cuenta.")
}
PLANS = {
 "survival": [
  ("Conseguí madera", "Talá árboles, fabricá una mesa de trabajo y herramientas de madera.", "🌳"),
  ("Piedra y refugio", "Conseguí piedra, herramientas mejores y construí un refugio antes de la noche.", "🏡"),
  ("Comida y cama", "Conseguí comida, lana y prepará una cama para establecer tu punto de aparición.", "🍖"),
  ("Hierro", "Explorá una cueva con antorchas, escudo y comida. Fundí hierro para mejorar tu equipo.", "⛏️"),
  ("Granja inicial", "Plantá trigo, papas o zanahorias y conseguí animales para reproducir.", "🌾"),
  ("Exploración", "Prepará mapa, brújula o coordenadas y explorá los alrededores.", "🧭"),
  ("Diamantes", "Prepará equipo y buscá diamantes con cuidado. No lleves todos tus objetos valiosos.", "💎"),
 ],
 "tecnico": [
  ("Recursos base", "Conseguí madera, piedra, carbón y organizá una estación de crafteo.", "🪵"),
  ("Hierro y cofres", "Conseguí hierro y armá almacenamiento clasificado por categorías.", "📦"),
  ("Granja de comida", "Construí una granja sencilla de cultivos para tener alimento constante.", "🌾"),
  ("Redstone inicial", "Experimentá con polvo, palancas, repetidores, pistones y puertas simples.", "🔴"),
  ("Primera automatización", "Diseñá una granja automática pequeña y probá que funcione correctamente.", "🤖"),
  ("Preparación Nether", "Prepará armadura, bloques, comida y una ruta segura hacia el Nether.", "🔥"),
  ("Centro técnico", "Conectá tus granjas y organizá una zona central de almacenamiento.", "🏭"),
 ],
 "hardcore": [
  ("Sobreviví al primer día", "Conseguí madera, piedra y comida. Construí un refugio antes de que anochezca.", "🛡️"),
  ("Defensa y luz", "Fabricá escudo, armadura si es posible e iluminá la base y sus alrededores.", "🏡"),
  ("Comida segura", "Asegurá una fuente estable de comida. No salgas de aventura con hambre.", "🥕"),
  ("Minería preparada", "Llevá escudo, bloques, comida y cubo de agua. Nunca bajes sin plan de salida.", "⛏️"),
  ("Equipo mejorado", "Mejorá armadura y herramientas. Evitá combates que no sean necesarios.", "🧰"),
  ("Rutas de escape", "Marcá coordenadas, caminos y refugios de emergencia.", "🧭"),
  ("Evaluá el riesgo", "Revisá equipo, comida y seguridad antes de explorar lugares peligrosos.", "💀"),
 ]
}
TIPS = [
 ("No piques recto hacia abajo", "Usá escaleras o una mina en diagonal para reducir el riesgo de caídas y lava."),
 ("Llevá comida extra", "La exploración consume hambre. Guardá una reserva para el viaje de regreso."),
 ("Marcá las coordenadas", "Anotá la ubicación de tu base y de lugares importantes."),
 ("Iluminá tu base", "Colocá antorchas en zonas oscuras y revisá cuevas cercanas."),
 ("Usá escudo", "Es una defensa muy útil contra esqueletos y otros enemigos."),
 ("Guardá tus objetos valiosos", "Antes de una expedición, dejá materiales difíciles de conseguir en un cofre."),
 ("Hacé una copia del mundo", "Si tu mundo es importante, guardá backups periódicos desde tu dispositivo.")
]

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS worlds(
        id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT NOT NULL, name TEXT NOT NULL,
        mode TEXT NOT NULL, start_date TEXT NOT NULL, edition TEXT NOT NULL,
        notes TEXT DEFAULT '', created_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT, world_id INTEGER NOT NULL,
        day INTEGER NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL,
        done INTEGER DEFAULT 0, FOREIGN KEY(world_id) REFERENCES worlds(id))""")
def owner():
    if "owner" not in session: session["owner"]=str(uuid.uuid4())
    return session["owner"]
def get_world(wid):
    with connect() as c: return c.execute("SELECT * FROM worlds WHERE id=? AND owner=?",(wid,owner())).fetchone()
@app.route("/")
def index():
    init_db()
    with connect() as c: worlds=c.execute("SELECT * FROM worlds WHERE owner=? ORDER BY id DESC",(owner(),)).fetchall()
    return render_template("index.html", worlds=worlds, modes=MODES)
@app.post("/create")
def create():
    init_db()
    name=request.form.get("name","Mi mundo").strip()[:60] or "Mi mundo"
    mode=request.form.get("mode","survival")
    if mode not in MODES: mode="survival"
    start=request.form.get("start_date") or date.today().isoformat()
    try: date.fromisoformat(start)
    except ValueError: start=date.today().isoformat()
    edition=request.form.get("edition","Java / Bedrock")[:40]
    notes=request.form.get("notes","").strip()[:1000]
    with connect() as c:
        cur=c.execute("INSERT INTO worlds(owner,name,mode,start_date,edition,notes,created_at) VALUES(?,?,?,?,?,?,?)",
          (owner(),name,mode,start,edition,notes,datetime.now().isoformat(timespec="seconds")))
        wid=cur.lastrowid
        for n,(title,desc,emoji) in enumerate(PLANS[mode],1):
            c.execute("INSERT INTO tasks(world_id,day,title,description) VALUES(?,?,?,?)",(wid,n,emoji+" "+title,desc))
    return redirect(url_for("world",wid=wid))
@app.route("/world/<int:wid>")
def world(wid):
    w=get_world(wid)
    if not w: return redirect(url_for("index"))
    with connect() as c: tasks=c.execute("SELECT * FROM tasks WHERE world_id=? ORDER BY day,id",(wid,)).fetchall()
    today=max(1,(date.today()-date.fromisoformat(w["start_date"])).days+1)
    done=sum(t["done"] for t in tasks); progress=round(done/len(tasks)*100) if tasks else 0
    return render_template("world.html",w=w,tasks=tasks,today=today,done=done,progress=progress,tips=TIPS)
@app.post("/task/<int:tid>/toggle")
def toggle(tid):
    with connect() as c:
        t=c.execute("SELECT tasks.* FROM tasks JOIN worlds ON worlds.id=tasks.world_id WHERE tasks.id=? AND worlds.owner=?",(tid,owner())).fetchone()
        if t: c.execute("UPDATE tasks SET done=? WHERE id=?",(0 if t["done"] else 1,tid))
    return redirect(request.referrer or url_for("index"))
@app.post("/world/<int:wid>/add")
def add(wid):
    if not get_world(wid): return redirect(url_for("index"))
    title=request.form.get("title","").strip()[:90]
    desc=request.form.get("description","").strip()[:240] or "Objetivo personalizado"
    try: day=max(1,int(request.form.get("day","1")))
    except ValueError: day=1
    if title:
        with connect() as c: c.execute("INSERT INTO tasks(world_id,day,title,description) VALUES(?,?,?,?)",(wid,day,title,desc))
    return redirect(url_for("world",wid=wid))
@app.post("/world/<int:wid>/delete")
def delete(wid):
    if get_world(wid):
        with connect() as c:
            c.execute("DELETE FROM tasks WHERE world_id=?",(wid,)); c.execute("DELETE FROM worlds WHERE id=?",(wid,))
    return redirect(url_for("index"))
@app.route("/tips")
def tips(): return render_template("tips.html",tips=TIPS)
@app.route("/manifest.json")
def manifest(): return send_from_directory(".", "manifest.json", mimetype="application/manifest+json")
@app.route("/service-worker.js")
def service_worker():
    response = send_from_directory(".", "service-worker.js", mimetype="application/javascript")
    response.headers["Service-Worker-Allowed"] = "/"
    return response
@app.route("/health")
def health(): return jsonify(status="ok",app="Survival Hub")
if __name__=="__main__":
    init_db(); app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
