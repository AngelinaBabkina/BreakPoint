from decimal import Decimal
import os
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
from calculations import to_kopecks, calculate, fmt
import database

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
if not app.config['SECRET_KEY'] or app.config['SECRET_KEY'] == 'replace-with-a-random-secret':
    raise RuntimeError('Не задан SECRET_KEY. Скопируйте .env.example в .env и задайте секрет, либо экспортируйте переменную окружения.')
CSRFProtect(app)
database.init_db()

@app.template_filter('rub')
def rub(value):
    return fmt(value)

@app.template_filter('kopecks')
def kopecks(value):
    from calculations import money
    return fmt(money(value))

@app.context_processor
def inject_helpers():
    return {'fmt': fmt}

@app.get('/')
def index():
    scenarios = database.all_scenarios()
    return render_template('index.html', scenarios=scenarios)

@app.route('/scenario/new', methods=['GET', 'POST'])
def new_scenario():
    return scenario_form()

@app.route('/scenario/<int:sid>/edit', methods=['GET', 'POST'])
def edit_scenario(sid):
    item = database.get_scenario(sid)
    if not item: abort(404)
    return scenario_form(item)

def scenario_form(item=None):
    values = {
        'name': item['name'] if item else '',
        'price': f"{item['price'] / 100:.2f}" if item else '',
        'variable_cost': f"{item['variable_cost'] / 100:.2f}" if item else '',
        'fixed_cost': f"{item['fixed_cost'] / 100:.2f}" if item else '',
        'planned_quantity': str(item['planned_quantity']) if item else '',
    }
    errors = {}
    if request.method == 'POST':
        values = {key: request.form.get(key, '').strip() for key in values}
        name = values['name']
        if not name:
            errors['name'] = 'Укажите название бизнеса.'
        elif len(name) > 100:
            errors['name'] = 'Название не должно превышать 100 символов.'
        parsed = {}
        for field, label in [('price', 'Цена'), ('variable_cost', 'Переменные затраты'), ('fixed_cost', 'Постоянные затраты')]:
            try:
                parsed[field] = to_kopecks(values[field])
                if field == 'price' and parsed[field] <= 0:
                    errors[field] = 'Цена должна быть больше нуля.'
            except ValueError as exc:
                errors[field] = str(exc)
        raw_q = values['planned_quantity']
        if not raw_q.isdigit():
            errors['planned_quantity'] = 'Введите целое неотрицательное количество.'
        else:
            parsed['planned_quantity'] = int(raw_q)
        if not errors:
            data = {
                'name': name, 'price': parsed['price'],
                'variable_cost': parsed['variable_cost'], 'fixed_cost': parsed['fixed_cost'],
                'planned_quantity': parsed['planned_quantity'],
            }
            sid = item['id'] if item else None
            database.save_scenario(data, sid)
            flash('Сценарий сохранён.', 'success')
            saved = database.get_scenario(sid) if sid else database.all_scenarios()[0]
            return redirect(url_for('results', sid=saved['id']))
    return render_template('calculator.html', item=item, values=values, errors=errors)

@app.get('/scenario/<int:sid>')
def results(sid):
    item = database.get_scenario(sid)
    if not item: abort(404)
    result = calculate(item['price'], item['variable_cost'], item['fixed_cost'], item['planned_quantity'])
    return render_template('results.html', item=item, result=result)

@app.post('/scenario/<int:sid>/delete')
def delete(sid):
    database.delete_scenario(sid)
    flash('Сценарий удалён.', 'success')
    return redirect(url_for('index'))

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    scenarios = database.all_scenarios()
    selected, rows = [], []
    if request.method == 'POST':
        ids = request.form.getlist('scenario_ids')[:3]
        for sid in ids:
            if not sid.isdigit():
                continue
            item = database.get_scenario(int(sid))
            if item and item['id'] not in [x['id'] for x in selected]:
                selected.append(item)
        rows = [(item, calculate(item['price'], item['variable_cost'], item['fixed_cost'], item['planned_quantity'])) for item in selected]
    return render_template('comparison.html', scenarios=scenarios, rows=rows, selected=selected)

@app.cli.command('seed-demo')
def seed_demo_command():
    database.seed_demo()
    print('Демонстрационные сценарии добавлены (повторный запуск не создаёт дубли).')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=os.environ.get('FLASK_DEBUG') == '1')
