from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///todo.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Todo(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    is_completed = db.Column(db.Boolean, default=False)  # NEW field

    def __repr__(self):
        return f"{self.sno} - {self.title}"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['desc']
        todo = Todo(title=title, desc=desc)
        db.session.add(todo)
        db.session.commit()
        return redirect(url_for('index'))

    all_todos = Todo.query.filter_by(is_completed=False).all()
    return render_template('index.html', todos=all_todos)

@app.route('/delete/<int:sno>')
def delete(sno):
    todo = Todo.query.get_or_404(sno)
    db.session.delete(todo)
    db.session.commit()
    return redirect(url_for('index'))


@app.route('/update/<int:sno>', methods=['GET', 'POST'])
def update(sno):
    todo = Todo.query.get_or_404(sno)
    if request.method == 'POST':
        todo.title = request.form['title']
        todo.desc = request.form['desc']
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('update.html', todo=todo)


@app.route('/complete/<int:sno>')
def complete(sno):
    todo = Todo.query.get_or_404(sno)
    todo.is_completed = True
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/completed')
def completed_tasks():
    todos = Todo.query.filter_by(is_completed=True).all()
    return render_template('completed.html', todos=todos)


@app.route('/search', methods=['GET', 'POST'])
def search():
    todos = []
    if request.method == 'POST':
        keyword = request.form['keyword']
        todos = Todo.query.filter(
            Todo.title.contains(keyword) | Todo.desc.contains(keyword)
        ).all()
    return render_template('search.html', todos=todos)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
from flask_migrate import Migrate
migrate = Migrate(app, db)
