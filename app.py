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
TOTAL_PLAN_DAYS = 2007


LONG_TASKS = {
 'survival': [('Expandí tu refugio','Ampliá tu casa y protegé la zona.','🏡'),('Explorá un bioma','Visitá un bioma nuevo y anotá coordenadas.','🧭'),('Mejorá cultivos','Ampliá tu granja y guardá semillas.','🌾'),('Expedición minera','Prepará comida, antorchas y escudo.','⛏️'),('Decorá tu base','Agregá caminos, jardines e iluminación.','🪴'),('Asegurá recursos','Reponé madera, piedra, carbón e hierro.','📦'),('Puesto avanzado','Construí un refugio lejos de tu base.','🏕️'),('Visitá una estructura','Explorá una estructura y guardá el botín.','🏛️'),('Mejorá tu equipo','Repará y encantá herramientas y armadura.','🛡️'),('Ruta comercial','Organizá aldeanos y puestos de trabajo.','💚'),('Construí un puente','Conectá dos zonas separadas.','🌉'),('Ordená el almacén','Clasificá cofres y etiquetá materiales.','🗄️'),('Explorá el océano','Buscá tesoros y explorá con cuidado.','🌊'),('Mega construcción','Reuní materiales para un proyecto grande.','🏗️'),('Mantenimiento','Revisá granjas, caminos y seguridad.','🔧')],
 'tecnico': [('Optimización de granja','Medí el rendimiento y mejorá recolección.','⚙️'),('Circuito de redstone','Construí un circuito con repetidores o pistones.','🔴'),('Clasificador','Diseñá y probá un filtro de objetos.','📦'),('Granja de experiencia','Planificá una fuente segura de experiencia.','✨'),('Transporte de objetos','Conectá cofres con tolvas o vagonetas.','🚂'),('Granja de materiales','Diseñá una granja para un recurso útil.','🏭'),('Centro de control','Agrupá palancas e indicadores.','🎛️'),('Mejorá eficiencia','Reducí recorridos y puntos de atasco.','📈'),('Proyecto de aldeanos','Organizá puestos de trabajo e intercambios.','🧑‍🌾'),('Almacén automático','Ampliá el almacenamiento clasificado.','🗃️'),('Prueba de seguridad','Verificá que tus mecanismos sean seguros.','🧪'),('Nueva automatización','Automatizá una tarea repetitiva.','🤖'),('Red de transporte','Conectá instalaciones con vías o caminos.','🚄'),('Documentá el diseño','Anotá materiales y funcionamiento.','📐'),('Mantenimiento técnico','Revisá tolvas, cofres y circuitos.','🛠️')],
 'hardcore': [('Inspección de seguridad','Revisá iluminación, entradas y salidas.','🛡️'),('Reserva de emergencia','Guardá comida y equipo en un refugio seguro.','🎒'),('Exploración controlada','Visitá una zona cercana y regresá seguro.','🧭'),('Refuerzo de base','Mejorá muros, iluminación y rutas de escape.','🏰'),('Minería conservadora','Llevá bloques, agua y ruta de salida.','⛏️'),('Revisión de equipo','Repará armadura, escudo y herramientas.','🧰'),('Ruta alternativa','Prepará otro camino seguro a casa.','🛤️'),('Abastecimiento','Asegurá comida renovable y provisiones.','🥕'),('Expedición planificada','Definí destino, inventario y retirada.','🗺️'),('Guardá objetos valiosos','Dejá objetos raros antes de salir.','💎'),('Defensa perimetral','Iluminá el perímetro de tu base.','🔦'),('Puesto avanzado','Construí un refugio intermedio.','🏕️'),('Preparación Nether','Revisá resistencia al fuego y coordenadas.','🔥'),('Evaluá riesgos','Evitá combates innecesarios.','⚠️'),('Mantenimiento preventivo','Revisá equipo, comida y rutas.','✅')]
}

def task_for_day(mode, day, minutes=60):
    minutes = int(minutes or 60)
    if day <= len(PLANS[mode]):
        title, desc, emoji = PLANS[mode][day - 1]
    else:
        pool = LONG_TASKS[mode]
        phase = 'Consolidación' if day <= 30 else 'Expansión' if day <= 100 else 'Desarrollo' if day <= 365 else 'Especialización' if day <= 1000 else 'Legado'
        title, desc, emoji = pool[(day - len(PLANS[mode]) - 1) % len(pool)]
        title = f'Día {day}: {title} · {phase}'

    if day == 1 and mode in ('survival', 'hardcore'):
        if minutes <= 30:
            title, desc = 'Primeros recursos y refugio rápido', 'Conseguí 8–12 troncos, fabricá mesa y herramientas básicas, reuní algo de comida y prepará un refugio temporal. No hace falta terminar una casa.'
        elif minutes <= 60:
            title, desc = 'Primera noche bajo control', 'Conseguí 16–24 troncos, herramientas de piedra, comida y un refugio iluminado. Si encontrás lana, prepará una cama; si no, dejalo para otra sesión.'
        elif minutes <= 90:
            title, desc = 'Base inicial y primera noche', 'Conseguí madera y piedra, fabricá herramientas, asegurá comida y construí una base inicial iluminada. Intentá conseguir cama y organizar un cofre.'
        else:
            title, desc = 'Fundación de tu mundo', 'Conseguí recursos, herramientas de piedra, comida y cama. Construí un refugio seguro, iluminá el perímetro y prepará almacenamiento.'
    elif day == 1 and mode == 'tecnico':
        if minutes <= 30:
            title, desc = 'Puesto de trabajo básico', 'Conseguí 8–12 troncos, fabricá mesa, herramientas básicas y un horno. Guardá los recursos y marcá la zona de tu futura base técnica.'
        elif minutes <= 60:
            title, desc = 'Estación técnica inicial', 'Conseguí madera, piedra y carbón; fabricá herramientas de piedra, horno, cofres y mesa de trabajo. Elegí una zona plana para futuras máquinas.'
        else:
            title, desc = 'Fundación del centro técnico', 'Prepará estación de crafteo, hornos, cofres y una zona plana. Reuní piedra, carbón y algo de hierro; no empieces aún una granja enorme.'
    elif minutes <= 30:
        desc += ' Priorizá el primer paso y dejá anotado qué falta para la próxima sesión.'
    elif minutes <= 60:
        desc += ' Concentrate en el objetivo principal; no intentes hacer varias construcciones grandes en una sola sesión.'
    elif minutes <= 90:
        desc += ' Si terminás lo principal, avanzá una mejora pequeña relacionada.'
    else:
        desc += ' Además del objetivo principal, reuní materiales y dejá preparada la siguiente etapa.'

    label = '30 min' if minutes <= 30 else '1 hora' if minutes <= 60 else '1 h 30' if minutes <= 90 else '2 horas' if minutes <= 120 else '3 h+'
    return (day, f'{emoji} {title} · {label}', desc)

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
    global DB
    try:
        c = sqlite3.connect(DB)
    except sqlite3.OperationalError:
        # Si quedó configurada una ruta de disco que ya no existe en Render,
        # usar el filesystem local para que la aplicación siga arrancando.
        fallback = os.path.join(os.getcwd(), "survival_hub.db")
        if os.path.abspath(DB) == os.path.abspath(fallback):
            raise
        DB = fallback
        c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c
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
        columns = {row[1] for row in c.execute('PRAGMA table_info(worlds)').fetchall()}
        if 'play_minutes' not in columns:
            c.execute('ALTER TABLE worlds ADD COLUMN play_minutes INTEGER NOT NULL DEFAULT 60')
def ensure_world_plan(wid, mode, minutes=60):
    with connect() as c:
        existing = {row[0] for row in c.execute('SELECT day FROM tasks WHERE world_id=?', (wid,)).fetchall()}
        missing = [task_for_day(mode, day, minutes) for day in range(1, TOTAL_PLAN_DAYS + 1) if day not in existing]
        c.executemany('INSERT INTO tasks(world_id,day,title,description) VALUES(?,?,?,?)',
                      [(wid, day, title, desc) for day, title, desc in missing])
        # Actualiza la misión principal de cada día sin tocar su estado ni objetivos personalizados.
        primary = c.execute('SELECT MIN(id), day FROM tasks WHERE world_id=? GROUP BY day', (wid,)).fetchall()
        for task_id, day in primary:
            _, title, desc = task_for_day(mode, day, minutes)
            c.execute('UPDATE tasks SET title=?, description=? WHERE id=?', (title, desc, task_id))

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
    try: play_minutes = int(request.form.get("play_minutes", "60"))
    except ValueError: play_minutes = 60
    if play_minutes not in (30, 60, 90, 120, 180): play_minutes = 60
    with connect() as c:
        cur=c.execute("INSERT INTO worlds(owner,name,mode,start_date,edition,notes,created_at,play_minutes) VALUES(?,?,?,?,?,?,?,?)",
          (owner(),name,mode,start,edition,notes,datetime.now().isoformat(timespec="seconds"),play_minutes))
        wid=cur.lastrowid
        c.executemany("INSERT INTO tasks(world_id,day,title,description) VALUES(?,?,?,?)",
                      [(wid, day, title, desc) for day, title, desc in
                       (task_for_day(mode, n, play_minutes) for n in range(1, TOTAL_PLAN_DAYS + 1))])
    return redirect(url_for("world",wid=wid))
@app.route("/world/<int:wid>")
def world(wid):
    init_db()
    w=get_world(wid)
    if not w: return redirect(url_for("index"))
    ensure_world_plan(wid, w['mode'], w['play_minutes'])
    with connect() as c:
        next_task = c.execute("""SELECT t.day FROM tasks t
            JOIN (SELECT MIN(id) AS id FROM tasks WHERE world_id=? GROUP BY day) p ON p.id=t.id
            WHERE t.done=0 ORDER BY t.day LIMIT 1""", (wid,)).fetchone()
    # El día avanza cuando completás la sesión, no porque pasó una fecha del calendario.
    today = next_task['day'] if next_task else TOTAL_PLAN_DAYS
    try: page_start=max(1,min(TOTAL_PLAN_DAYS,int(request.args.get('from_day',today))))
    except ValueError: page_start=today
    page_end=min(TOTAL_PLAN_DAYS,page_start+13)
    with connect() as c:
        tasks=c.execute("SELECT * FROM tasks WHERE world_id=? ORDER BY day,id",(wid,)).fetchall()
        visible=c.execute("SELECT * FROM tasks WHERE world_id=? AND day BETWEEN ? AND ? ORDER BY day,id",(wid,page_start,page_end)).fetchall()
    done=sum(t['done'] for t in tasks); progress=round(done/TOTAL_PLAN_DAYS*100) if tasks else 0
    return render_template('world.html',w=w,tasks=visible,today=today,done=done,progress=progress,
                           total_days=TOTAL_PLAN_DAYS,page_start=page_start,page_end=page_end,tips=TIPS,play_minutes=w['play_minutes'])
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
    try: day=max(1,min(TOTAL_PLAN_DAYS,int(request.form.get("day","1"))))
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

@app.route("/guide")
def guide():
    stages = [
      ("🪵","ETAPA 01 · INICIO","Primeros pasos","Asegurá recursos básicos y sobreviví a las primeras noches.",["Talá madera y fabricá herramientas","Construí refugio e iluminá la zona","Conseguí cama, comida y escudo"]),
      ("⛏️","ETAPA 02 · MINERÍA","Hierro y diamantes","Prepará expediciones con equipo, antorchas y rutas de salida.",["Fabricá pico de hierro y cubo","Buscá diamantes con cuidado","Encantá equipo y prepará yunques"]),
      ("🌾","ETAPA 03 · ESTABILIDAD","Una base autosuficiente","Construí sistemas que te den comida, materiales y experiencia.",["Granja de cultivos y animales","Zona de almacenamiento ordenada","Granja de experiencia y aldeanos"]),
      ("🔥","ETAPA 04 · NETHER","Dimensión peligrosa","Prepará resistencia al fuego, bloques y coordenadas antes de entrar.",["Conseguí varas de blaze y verrugas","Intercambiá con piglins","Buscá fortalezas y restos de bastión"]),
      ("🐉","ETAPA 05 · EL END","El desafío final","Llevá arcos, flechas, bloques, comida y perlas de ender.",["Encontrá la fortaleza","Activá el portal del End","Derrotá al Ender Dragon y explorá"]),
      ("🏗️","ETAPA 06 · ENDGAME","Tu mundo definitivo","Convertí tu mundo en un proyecto a largo plazo.",["Construí granjas avanzadas","Conseguí élitros y shulkers","Diseñá una mega base y caminos"])
    ]
    checklist = ["Armadura y escudo","Pico y herramientas de repuesto","Comida suficiente","Antorchas y bloques","Cubo de agua","Cama (si corresponde)","Arco y flechas","Coordenadas anotadas","Cofre para objetos valiosos","Plan de regreso"]
    return render_template("guide.html", stages=stages, checklist=checklist)

@app.route("/tools")
def tools():
    return render_template("tools.html")

@app.route("/achievements")
def achievements():
    with connect() as c:
        worlds = c.execute("SELECT COUNT(*) FROM worlds WHERE owner=?", (owner(),)).fetchone()[0]
        totals = c.execute("SELECT COUNT(*), COALESCE(SUM(done),0) FROM tasks JOIN worlds ON worlds.id=tasks.world_id WHERE worlds.owner=?", (owner(),)).fetchone()
    total, done = totals[0], totals[1]
    rate = round(done / total * 100) if total else 0
    stats = {"worlds": worlds, "tasks": done, "total": total, "rate": rate}
    achievements = [
      ("🌱","Primera aventura","Creá tu primer mundo.",worlds >= 1),
      ("🎯","Primer objetivo","Completá al menos un objetivo.",done >= 1),
      ("⚒️","Manos a la obra","Completá 10 objetivos.",done >= 10),
      ("🏅","Constructor constante","Completá 25 objetivos.",done >= 25),
      ("🌍","Multimundial","Creá 3 mundos.",worlds >= 3),
      ("💯","Perfeccionista","Completá todos los objetivos de tus mundos.",total > 0 and done == total),
    ]
    return render_template("achievements.html", stats=stats, achievements=achievements)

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
