from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'calmpass_secret_2026'

# ── ADMIN GESLO — ZAMENJAJ S SVOJIM! ────────────────────────────────────────
ADMIN_GESLO = 'calmpass2026'

# ── BAZA PODATKOV ────────────────────────────────────────────────────────────
DB_POT = 'calmpass.db'

def init_db():
    """Ustvari tabelo za anonimne odgovore ob prvem zagonu"""
    conn = sqlite3.connect(DB_POT)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS odgovori (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        datum        TEXT,
        spanje       TEXT,
        ucenje_cas   TEXT,
        telefon      TEXT,
        sport        TEXT,
        socialno     TEXT,
        ucenje_ure   TEXT,
        pocutje      TEXT,
        tip_ucenca   TEXT,
        raven_stresa TEXT,
        tocke        INTEGER
    )''')
    conn.commit()
    conn.close()

init_db()

def shrani_odgovor(podatki, raven_stresa, tip_ucenca, tocke):
    """Shrani anonimni odgovor v bazo podatkov"""
    conn = sqlite3.connect(DB_POT)
    c = conn.cursor()
    c.execute('''INSERT INTO odgovori
        (datum, spanje, ucenje_cas, telefon, sport, socialno, ucenje_ure, pocutje, tip_ucenca, raven_stresa, tocke)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (
            datetime.now().strftime('%d.%m.%Y %H:%M'),
            podatki.get('spanje', ''),
            podatki.get('ucenje_cas', ''),
            podatki.get('telefon', ''),
            podatki.get('sport', ''),
            podatki.get('socialno', ''),
            podatki.get('ucenje_ure', ''),
            podatki.get('pocutje', ''),
            tip_ucenca,
            raven_stresa,
            tocke
        )
    )
    conn.commit()
    conn.close()

# ── NASVETI PO KOMBINACIJAH ──────────────────────────────────────────────────
NASVETI = {
    ("nizek", "vizualni"): """Odlično! Tvoje navade so zdrave in stres imaš pod nadzorom. 😊

Nasveti za tebe:
1. Naredi barvni povzetek snovi — miselni vzorec ali diagram ti bo pomagal, da snov res razumeš, ne samo naučiš.
2. Pred testom si enkrat poglej svoje zapiske in poudarjene dele — kratka osvežitev je dovolj.
3. Nadaljuj z dosedanjimi navadami: tvoj ritem spanja in učenja deluje!

Tehnika sproščanja: Zapri oči in za 2 minuti vizualiziraj uspešen test — vstopi v učilnico, odgovori na vprašanja, zapusti z nasmehom.""",

    ("nizek", "slusni"): """Super! Tvoj stres je nizek in to je odličen znak. 😊

Nasveti za tebe:
1. Dan pred testom razloži snov prijatelju ali naglas samemu sebi — slušni tipi se učinkovito učijo z razlago.
2. Med učenjem pusti tih instrumentalni soundtrack — pomaga pri koncentraciji.
3. Zjutraj pred testom si naglas ponovi ključne pojme — tvoj um bo osvežen in pripravljen.

Tehnika sproščanja: Globoko vdihni skozi nos (4 sekunde), zadržaj (4 sekunde), počasi izdihni (6 sekund). Ponovi 3-krat.""",

    ("nizek", "kinestetični"): """Odlično stanje! Tvoj stres je pod nadzorom. 😊

Nasveti za tebe:
1. Naredi kratke teste ali vaje iz snovi — kinestetični tipi se naučijo z delom, ne z branjem.
2. Med učenjem si zapisuj — pisanje utrjuje znanje.
3. Pred testom se kratek sprehod — gibanje pomaga, da se informacije utrdijo v spomin.

Tehnika sproščanja: Stisni pest za 5 sekund, nato sprosti. Ponovi 5-krat — sprostitev mišic pomiri tudi misli.""",

    ("srednji", "vizualni"): """Stres je opaziti, ampak nič takšnega kar ne bi mogel obvladati. 💪

Nasveti za tebe:
1. Naredi barvni miselni vzorec celotne snovi — vizualizacija ti pomaga videti celotno sliko in zmanjša občutek preobremenjenosti.
2. Razdeli snov na manjše dele in jo prečrtuj ko jo obvladaš — napredek je viden in motivirajoč.
3. Zmanjšaj čas na telefonu za 30 minut in ga nadomesti z enim ciklom učenja (25 min učenje, 5 min odmor).

Tehnika sproščanja: Poglej okrog sebe in poišči 5 stvari ki jih vidiš, 4 ki jih slišiš, 3 ki se jih dotakneš. Ta tehnika te vrne v sedanji trenutek.""",

    ("srednji", "slusni"): """Stres je prisoten, ampak ga obvladaš. Skupaj ga zmanjšamo! 💪

Nasveti za tebe:
1. Poišči sošolca in si izmenjajta razlago snovi — poučevanje drugega je najboljši način učenja za slušni tip.
2. Posnamite razlago na telefon in jo poslušaj med hojo — gibanje + poslušanje je zelo učinkovito.
3. Spij kozarec vode, naredi 10 počepov — kratko gibanje zmanjša stresni hormon kortizol.

Tehnika sproščanja: Vdihni globoko in med izdihom v mislih reci "mirno." Ponovi 5-krat počasi.""",

    ("srednji", "kinestetični"): """Stres je opaziti, ampak si na pravi poti. 💪

Nasveti za tebe:
1. Reši vsaj 5 primerov ali nalog iz snovi — kinestetični tipi se naučijo z vadbo, ne z branjem.
2. Razdeli učenje na 25-minutne bloke z 5-minutnimi odmori (Pomodoro tehnika) — prepreči preutrujenost.
3. Pojdi na 15-minutni sprehod pred učenjem — gibanje izboljša koncentracijo in zmanjša stres.

Tehnika sproščanja: Vstani, pretegni roke nad glavo, globoko vdihni, počasi spusti. Ponovi 3-krat.""",

    ("visok", "vizualni"): """Stres je visok, ampak to ni konec sveta. Tukaj je konkreten načrt! 🫂

Nasveti za tebe:
1. ZDAJ naredi en preprost miselni vzorec — samo glavne točke, brez podrobnosti. En pogled na celotno sliko zmanjša občutek kaosa.
2. Ugasni telefon za naslednji 1 uro. Samo eno uro. Potem se odloči naprej.
3. Napiši na papir 3 stvari ki jih ZA GOTOVO znaš iz te snovi — to ti bo vrnilo samozavest.

Tehnika sproščanja: Položi roke na trebuh. Vdihni tako globoko da dvigneš roke. Zadrži 3 sekunde. Počasi izdihni. Ponovi 5-krat.""",

    ("visok", "slusni"): """Stres je visok, ampak si ga sposoben obvladati. Korak za korakom! 🫂

Nasveti za tebe:
1. Pokliči sošolca in mu razloži eno poglavje — med razlago boš ugotovil kaj znaš in kaj ne. To je bolj koristno kot paničarenje.
2. Nastavi timer na 25 minut, razloži snov naglas samemu sebi, potem 5 minut odmora. En blok naenkrat.
3. Izogibaj se socialnim omrežjem ta večer — negativne primerjave s sošolci povečajo stres.

Tehnika sproščanja: Naglas si reci: "Naredil bom kar morem in to je dovolj." Zvok lastnega glasu ima pomirjujoč učinek.""",

    ("visok", "kinestetični"): """Stres je visok, ampak akcija je tvoj zaveznik. Začnimo takoj! 🫂

Nasveti za tebe:
1. Vstani in se 5 minut gibaj — skakanje, hoja, karkoli. Fizična aktivnost direktno znižuje stresni hormon in ti bo takoj bolje.
2. Vzemi papir in napiši VSE kar veš o temi — ne misli, samo piši. Potem boš videl da veš več kot si mislil.
3. Razdeli preostalo snov na majhne kose in rešuj en košček naenkrat. Ne gledaj celote — samo naslednji korak.

Tehnika sproščanja: Stisni obe pesti čim močneje (7 sekund), nato popolnoma sprosti (15 sekund). Ponovi 3-krat."""
}

def izracunaj_stres(podatki):
    tocke = 0
    spanje = podatki.get('spanje', '')
    if spanje == 'manj5':    tocke += 3
    elif spanje == '5do6':   tocke += 2
    elif spanje == '6do7':   tocke += 1

    ucenje_cas = podatki.get('ucenje_cas', '')
    if ucenje_cas == 'dan_prej':  tocke += 3
    elif ucenje_cas == '2_3_dni': tocke += 1

    telefon = podatki.get('telefon', '')
    if telefon == 'vec3':   tocke += 2
    elif telefon == '2do3': tocke += 1

    sport = podatki.get('sport', '')
    if sport == 'nikoli': tocke += 2
    elif sport == '1x':   tocke += 1

    pocutje = podatki.get('pocutje', '')
    if pocutje == 'panicim':        tocke += 3
    elif pocutje == 'zelo_stresno': tocke += 2
    elif pocutje == 'stresno':      tocke += 1

    socialno = podatki.get('socialno', '')
    if socialno in ['slabo', 'zelo_slabo']: tocke += 1

    if tocke <= 3:   return 'nizek', tocke
    elif tocke <= 7: return 'srednji', tocke
    else:            return 'visok', tocke

def dobi_tip_ucenca(podatki):
    tip = podatki.get('tip_ucenca', 'vizualni')
    tipi = {
        'vizualni':     'Vizualni tip učenca',
        'slusni':       'Slušni tip učenca',
        'kinestetični': 'Kinestetični tip učenca'
    }
    return tipi.get(tip, 'Vizualni tip učenca')

# ── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analiziraj', methods=['POST'])
def analiziraj():
    podatki = request.json
    raven_stresa, tocke = izracunaj_stres(podatki)
    tip_ucenca_kljuc = podatki.get('tip_ucenca', 'vizualni')
    tip_ucenca = dobi_tip_ucenca(podatki)
    nasveti = NASVETI.get(
        (raven_stresa, tip_ucenca_kljuc),
        NASVETI[('srednji', 'vizualni')]
    )
    # Shrani anonimno v bazo
    shrani_odgovor(podatki, raven_stresa, tip_ucenca, tocke)

    return jsonify({
        'raven_stresa': raven_stresa,
        'tip_ucenca':   tip_ucenca,
        'nasveti':      nasveti,
        'tocke':        tocke
    })

@app.route('/admin')
def admin():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn = sqlite3.connect(DB_POT)
    c = conn.cursor()
    c.execute('SELECT * FROM odgovori ORDER BY id DESC')
    odgovori = c.fetchall()
    skupaj = len(odgovori)
    nizek = sum(1 for o in odgovori if o[10] == 'nizek')
    srednji = sum(1 for o in odgovori if o[10] == 'srednji')
    visok = sum(1 for o in odgovori if o[10] == 'visok')
    conn.close()
    return render_template('admin.html',
        odgovori=odgovori, skupaj=skupaj,
        nizek=nizek, srednji=srednji, visok=visok)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    napaka = None
    if request.method == 'POST':
        if request.form.get('geslo') == ADMIN_GESLO:
            session['admin'] = True
            return redirect(url_for('admin'))
        napaka = 'Napačno geslo!'
    return render_template('admin_login.html', napaka=napaka)

@app.route('/admin/odjava')
def admin_odjava():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
