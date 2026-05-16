from flask import Flask, render_template_string, request, redirect
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)
client = MongoClient("mongodb://localhost:27017/")
db = client["hsk_words"]

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>HSK Word List</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        input, select { padding: 6px; margin: 4px; }
        button { padding: 6px 12px; cursor: pointer; }
        nav a { margin-right: 16px; }
    </style>
</head>
<body>
    <h1>HSK Word List</h1>
    <nav><a href="/">Words</a><a href="/levels">Levels</a><a href="/add_word">Add Word</a><a href="/add_level">Add Level</a></nav>
    {% block content %}{% endblock %}
</body>
</html>
"""

@app.route("/")
def index():
    words = list(db.words.find())
    levels = {str(l["_id"]): l["name"] for l in db.levels.find()}
    content = "<h2>Words</h2><table><tr><th>Word</th><th>Pinyin</th><th>Meaning</th><th>Level</th><th>Example</th><th>Action</th></tr>"
    for w in words:
        level_name = levels.get(str(w.get("level_id", "")), "?")
        content += f"<tr><td>{w['word']}</td><td>{w['pinyin']}</td><td>{w['meaning']}</td><td>{level_name}</td><td>{w.get('example_sentence','')}</td><td><a href='/delete_word/{w['_id']}'>Delete</a></td></tr>"
    content += "</table>"
    return render_template_string(HTML.replace("{% block content %}{% endblock %}", content))

@app.route("/levels")
def levels():
    all_levels = list(db.levels.find())
    content = "<h2>Levels</h2><table><tr><th>Level</th><th>Name</th><th>Description</th><th>Action</th></tr>"
    for l in all_levels:
        content += f"<tr><td>{l['level']}</td><td>{l['name']}</td><td>{l['description']}</td><td><a href='/delete_level/{l['_id']}'>Delete</a></td></tr>"
    content += "</table>"
    return render_template_string(HTML.replace("{% block content %}{% endblock %}", content))

@app.route("/add_word", methods=["GET", "POST"])
def add_word():
    if request.method == "POST":
        db.words.insert_one({
            "level_id": ObjectId(request.form["level_id"]),
            "word": request.form["word"],
            "pinyin": request.form["pinyin"],
            "meaning": request.form["meaning"],
            "example_sentence": request.form["example_sentence"]
        })
        return redirect("/")
    all_levels = list(db.levels.find())
    options = "".join(f"<option value='{l['_id']}'>{l['name']}</option>" for l in all_levels)
    content = f"""<h2>Add Word</h2>
    <form method="POST">
        <select name="level_id">{options}</select><br>
        <input name="word" placeholder="Word (e.g. 你好)" required><br>
        <input name="pinyin" placeholder="Pinyin" required><br>
        <input name="meaning" placeholder="Meaning" required><br>
        <input name="example_sentence" placeholder="Example sentence"><br>
        <button type="submit">Add Word</button>
    </form>"""
    return render_template_string(HTML.replace("{% block content %}{% endblock %}", content))

@app.route("/add_level", methods=["GET", "POST"])
def add_level():
    if request.method == "POST":
        db.levels.insert_one({
            "level": int(request.form["level"]),
            "name": request.form["name"],
            "description": request.form["description"]
        })
        return redirect("/levels")
    content = """<h2>Add Level</h2>
    <form method="POST">
        <input name="level" type="number" placeholder="Level number (1-6)" required><br>
        <input name="name" placeholder="Name (e.g. HSK 1)" required><br>
        <input name="description" placeholder="Description (e.g. Beginner)" required><br>
        <button type="submit">Add Level</button>
    </form>"""
    return render_template_string(HTML.replace("{% block content %}{% endblock %}", content))

@app.route("/delete_word/<id>")
def delete_word(id):
    db.words.delete_one({"_id": ObjectId(id)})
    return redirect("/")

@app.route("/delete_level/<id>")
def delete_level(id):
    db.levels.delete_one({"_id": ObjectId(id)})
    return redirect("/levels")

if __name__ == "__main__":
    app.run(debug=True)
    