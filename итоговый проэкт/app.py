from flask import Flask, render_template, jsonify, request
import json
import os
from datetime import datetime, date, timedelta

app = Flask(__name__)

# Путь к файлу с данными
DATA_FILE = 'subscriptions.json'

def load_data():
    """Загрузка данных из файла"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_data(data):
    """Сохранение данных в файл"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/api/subscriptions')
def get_all():
    """Получить все подписки"""
    subscriptions = load_data()
    
    # Добавляем расчеты
    for sub in subscriptions:
        cost = float(sub['cost'])
        if sub['periodicity'] == 'monthly':
            sub['yearly_cost'] = cost * 12
            sub['monthly_cost'] = cost
        else:
            sub['yearly_cost'] = cost
            sub['monthly_cost'] = round(cost / 12, 2)
        
        # Дата следующего списания
        pay_date = datetime.strptime(sub['payment_date'], '%Y-%m-%d')
        today = datetime.now()
        
        if sub['periodicity'] == 'monthly':
            while pay_date <= today:
                # Упрощенный расчет (без учета месяцев)
                pay_date = pay_date.replace(month=pay_date.month + 1 if pay_date.month < 12 else 1)
        else:
            while pay_date <= today:
                pay_date = pay_date.replace(year=pay_date.year + 1)
        
        sub['next_payment'] = pay_date.strftime('%Y-%m-%d')
    
    # Общая сумма в месяц
    monthly_total = sum(sub['monthly_cost'] for sub in subscriptions)
    
    # Ближайшие списания (3 дня)
    today = datetime.now()
    upcoming = []
    for sub in subscriptions:
        next_date = datetime.strptime(sub['next_payment'], '%Y-%m-%d')
        if 0 <= (next_date - today).days <= 3:
            upcoming.append(sub)
    
    return jsonify({
        'subscriptions': subscriptions,
        'monthly_total': round(monthly_total, 2),
        'upcoming': upcoming
    })

@app.route('/api/subscriptions', methods=['POST'])
def add_subscription():
    """Добавить подписку"""
    data = request.get_json()
    
    # Простая валидация
    if not data.get('service_name') or not data.get('cost') or not data.get('payment_date'):
        return jsonify({'error': 'Все поля обязательны'}), 400
    
    subscriptions = load_data()
    
    new_sub = {
        'id': len(subscriptions) + 1,
        'service_name': data['service_name'],
        'cost': float(data['cost']),
        'payment_date': data['payment_date'],
        'periodicity': data.get('periodicity', 'monthly')
    }
    
    subscriptions.append(new_sub)
    save_data(subscriptions)
    
    return jsonify({'message': 'Подписка добавлена!'}), 201

@app.route('/api/subscriptions/<int:sub_id>', methods=['DELETE'])
def delete_subscription(sub_id):
    """Удалить подписку"""
    subscriptions = load_data()
    subscriptions = [s for s in subscriptions if s['id'] != sub_id]
    save_data(subscriptions)
    return jsonify({'message': 'Удалено!'})

if __name__ == '__main__':
    print("=" * 50)
    print("Сервер запущен!")
    print("Откройте в браузере: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='127.0.0.1', port=5000)