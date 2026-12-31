
from flask import Flask, request, redirect, render_template_string
import sqlite3
import random

app = Flask(__name__)

# DATABASE
def database():
    con = sqlite3.connect("bosnia.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            title TEXT
        )
    """)
    con.commit()
    return con


# BOSNIAN TITLES
TITLES = {
    "ski": [
        "🎿 SKI KING VLAŠIĆ",
        "🏔️ GOSPODAR PLANINE",
        "🛷 KRALJ SANKANJA"
    ],
    "party": [
        "🪩 PARTY ANIMAL 2027",
        "🥂 MINISTAR ZA DOČEK",
        "🎧 DJ BALKANA"
    ],
    "food": [
        "🥙 ĆEVAPI COMMANDER",
        "☕ GOSPODIN MERAK",
        "👑 KRALJ BAŠČARŠIJE"
    ],
    "chaos": [
        "😂 BALKAN DRAMA KING",
        "😴 PROFESIONALNI SPAVAČ",
        "🔥 LEGENDA VLAŠIĆA"
    ]
}

QUESTIONS = [
    ("Kaj narediš zjutraj?", [
        ("Grem smučat 🎿", "ski"),
        ("Iščem hrano 🥙", "food"),
        ("Grem nazaj spat 😴", "chaos"),
        ("Pripravljam zabavo 🪩", "party")
    ]),
    ("Idealni dan na Vlašiću?", [
        ("Smučanje cel dan", "ski"),
        ("Ćevapi in kajmak", "food"),
        ("Zabava do jutra", "party"),
        ("Počivanje", "chaos")
    ]),
    ("Ko prijatelj pade na smučišču?", [
        ("Pomagam mu", "ski"),
        ("Se smejim 😂", "chaos"),
        ("Grem po hrano", "food"),
        ("Naredim posnetek", "party")
    ]),
    ("Kaj ob polnoči?", [
        ("Gledam ognjemet", "party"),
        ("Jem ćevape", "food"),
        ("Praznujem na polno", "party"),
        ("Že spim", "chaos")
    ]),
    ("Tvoja največja prednost?", [
        ("Smučarske sposobnosti", "ski"),
        ("Smisel za humor", "chaos"),
        ("Poznam dobro hrano", "food"),
        ("Znam narediti zabavo", "party")
    ]),
    ("Kaj bi izbral?", [
        ("Smuči in sneg", "ski"),
        ("Dobra hrana", "food"),
        ("Glasba in ples", "party"),
        ("Postelja in mir", "chaos")
    ]),
    ("Ko te prijatelji pokličejo ven?", [
        ("Gremo smučat!", "ski"),
        ("Samo če je hrana", "food"),
        ("KJE JE ZABAVA?!", "party"),
        ("Jutri mogoče", "chaos")
    ]),
    ("Kako se pripraviš na novo leto?", [
        ("Pripravim smučarsko opremo", "ski"),
        ("Pripravim hrano", "food"),
        ("Pripravim playlisto", "party"),
        ("Improviziram", "chaos")
    ]),
    ("Kaj te najbolj opisuje?", [
        ("Adrenalin", "ski"),
        ("Merak", "food"),
        ("Party", "party"),
        ("Kaos", "chaos")
    ]),
    ("Kakšen bo tvoj 2027?", [
        ("Leto smučanja", "ski"),
        ("Leto dobre hrane", "food"),
        ("Leto zabave", "party"),
        ("Leto nepozabnih neumnosti", "chaos")
    ])
]

HTML = """
<!DOCTYPE html>
<html lang="sl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BOSNIA 2027</title>
<style>
* { box-sizing: border-box; }
body {
    background: linear-gradient(135deg,#10151f,#293344,#10151f);
    color: white;
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 25px 15px;
}
.container {
    max-width: 650px;
    margin: auto;
    background: #1b2432;
    padding: 25px;
    border: 1px solid #d5ae55;
    border-radius: 20px;
    box-shadow: 0 0 30px #0008;
}
h1 {
    text-align: center;
    color: #f1ce7b;
    font-size: 38px;
}
.subtitle {
    text-align: center;
    color: #bbb;
    margin-bottom: 30px;
}
h2 { color: #f1ce7b; }
input[type=text] {
    width: 100%;
    padding: 15px;
    background: #10151f;
    color: white;
    border: 1px solid #d5ae55;
    border-radius: 10px;
    font-size: 16px;
}
button {
    width: 100%;
    padding: 15px;
    background: linear-gradient(90deg,#d5ae55,#f4d98d);
    color: #171717;
    border: 0;
    border-radius: 10px;
    font-weight: bold;
    font-size: 16px;
    cursor: pointer;
    margin-top: 15px;
}
.question {
    background: #293547;
    padding: 15px;
    border-radius: 12px;
    margin: 18px 0;
}
.option {
    display: block;
    padding: 12px;
    margin-top: 8px;
    background: #3a4659;
    border-radius: 8px;
    cursor: pointer;
}
.option:hover { background: #53617a; }
.result {
    text-align: center;
    padding: 25px 0;
}
.big {
    font-size: 28px;
    color: #f4d98d;
    font-weight: bold;
    margin: 25px 0;
}
table { width: 100%; border-collapse: collapse; }
td {
    padding: 12px 5px;
    border-bottom: 1px solid #455064;
}
a { color: #f4d98d; }
</style>
</head>
<body>
<div class="container">
<h1>🇧🇦 BOSNIA 2027</h1>
<div class="subtitle">🎿 VLAŠIĆ • SKI • PARTY • MERAK</div>

{% if mode == "home" %}
<h2>WHO ARE YOU?</h2>
<p>10 vprašanj. 12 nazivov. Ena legenda.</p>
<form action="/quiz" method="get">
<input type="text" name="name" maxlength="25"
placeholder="Vpiši ime ali vzdevek..." required>
<button>ZAČNI TEST 🚀</button>
</form>

{% elif mode == "quiz" %}
<h2>Živjo, {{ name }}! 😎</h2>
<p>Izberi en odgovor pri vsakem vprašanju.</p>
<form action="/result" method="post">
<input type="hidden" name="name" value="{{ name }}">
{% for question in questions %}
<div class="question">
<strong>{{ loop.index }}. {{ question[0] }}</strong>
{% set qindex = loop.index0 %}
{% for answer, category in question[1] %}
<label class="option">
<input type="radio" name="q{{ qindex }}" value="{{ category }}" required>
{{ answer }}
</label>
{% endfor %}
</div>
{% endfor %}
<button type="submit">RAZKRIJ MOJ NAZIV 🏆</button>
</form>

{% elif mode == "result" %}
<div class="result">
<h2>ČESTITAMO, {{ name }}!</h2>
<p>Tvoj bosanski naziv je:</p>
<div class="big">{{ title }}</div>
<p>Vlašić te ne bo nikoli pozabil! 😂</p>
<button onclick="location.href='/hall'">POGLEJ HALL OF FAME 🏆</button>
<button onclick="location.href='/'">NOVI TEST</button>
</div>

{% elif mode == "hall" %}
<h2>🏆 HALL OF FAME</h2>
<p>Legende Vlašića 2027:</p>
{% if results %}
<table>
<tr><td><b>IME</b></td><td><b>BOSANSKI NAZIV</b></td></tr>
{% for name, title in results %}
<tr><td>{{ name }}</td><td>{{ title }}</td></tr>
{% endfor %}
</table>
{% else %}
<p>Še ni rezultatov. Bodi prvi!</p>
{% endif %}
<button onclick="location.href='/'">NAZAJ</button>
{% endif %}
</div>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML, mode="home")


@app.route("/quiz")
def quiz():
    name = request.args.get("name", "").strip()[:25]
    if not name:
        return redirect("/")
    return render_template_string(
        HTML, mode="quiz", name=name, questions=QUESTIONS
    )


@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("name", "").strip()[:25]
    if not name:
        return redirect("/")

    scores = {
        "ski": 0,
        "party": 0,
        "food": 0,
        "chaos": 0
    }

    for i in range(len(QUESTIONS)):
        answer = request.form.get(f"q{i}")
        if answer in scores:
            scores[answer] += 1

    category = max(scores, key=scores.get)
    title = random.choice(TITLES[category])

    con = database()
    con.execute(
        "INSERT INTO results (name, title) VALUES (?, ?)",
        (name, title)
    )
    con.commit()
    con.close()

    return render_template_string(
        HTML, mode="result", name=name, title=title
    )


@app.route("/hall")
def hall():
    con = database()
    results = con.execute(
        "SELECT name, title FROM results ORDER BY id DESC"
    ).fetchall()
    con.close()

    return render_template_string(
        HTML, mode="hall", results=results
    )


if __name__ == "__main__":
    database().close()
    app.run(debug=True)
