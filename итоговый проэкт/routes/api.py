"""
API маршруты для менеджера подписок.
Определяет REST API эндпоинты для работы с подписками.
"""

from flask import Blueprint, jsonify, request, render_template
from typing import Tuple, Dict, Any

from models.storage import StorageManager
from services.calculator import SubscriptionCalculator
from services.notifier import PaymentNotifier
from services.validator import SubscriptionValidator
from models.subscription import Subscription
from config import Config

# Создание Blueprint для API
api_blueprint = Blueprint('api', __name__)

# Глобальная переменная для хранилища (инициализируется в app.py)
storage: StorageManager = None
notifier: PaymentNotifier = PaymentNotifier(Config.UPCOMING_DAYS)


def init_storage(storage_instance: StorageManager) -> None:
    """
    Инициализирует хранилище данных для API.
    
    Args:
        storage_instance (StorageManager): Экземпляр хранилища данных.
    """
    global storage
    storage = storage_instance


@api_blueprint.route('/')
def index() -> str:
    """
    Отображает главную страницу приложения.
    
    Returns:
        str: HTML страница с интерфейсом менеджера подписок.
    """
    return render_template('index.html')


@api_blueprint.route('/api/subscriptions', methods=['GET'])
def get_subscriptions() -> Tuple[Dict[str, Any], int]:
    """
    Возвращает список всех подписок с дополнительной информацией.
    
    Returns:
        Tuple[Dict, int]: JSON-ответ со списком подписок, статистикой
            и уведомлениями о ближайших списаниях.
    """
    subscriptions = storage.load_all()
    
    # Расчет статистики
    stats = SubscriptionCalculator.get_statistics(subscriptions)
    
    # Получение ближайших списаний
    upcoming = notifier.get_upcoming_payments(subscriptions)
    
    return jsonify({
        'subscriptions': [sub.to_dict() for sub in subscriptions],
        'statistics': stats,
        'upcoming_payments': [sub.to_dict() for sub in upcoming]
    }), 200


@api_blueprint.route('/api/subscriptions', methods=['POST'])
def create_subscription() -> Tuple[Dict[str, Any], int]:
    """
    Создает новую подписку.
    
    Принимает JSON с данными подписки, валидирует их
    и сохраняет в хранилище.
    
    Returns:
        Tuple[Dict, int]: JSON-ответ с созданной подпиской или списком ошибок.
    """
    data = request.get_json()
    
    # Валидация входных данных
    is_valid, errors = SubscriptionValidator.validate(data)
    
    if not is_valid:
        return jsonify({'errors': errors}), 400
    
    try:
        # Создание объекта подписки
        subscription = Subscription(
            service_name=data['service_name'],
            cost=float(data['cost']),
            payment_date=data['payment_date'],
            periodicity=data['periodicity']
        )
        
        # Сохранение в хранилище
        saved_subscription = storage.save(subscription)
        
        return jsonify(saved_subscription.to_dict()), 201
        
    except ValueError as e:
        return jsonify({'errors': [str(e)]}), 400


@api_blueprint.route('/api/subscriptions/<int:subscription_id>', methods=['PUT'])
def update_subscription(subscription_id: int) -> Tuple[Dict[str, Any], int]:
    """
    Обновляет существующую подписку.
    
    Args:
        subscription_id (int): ID подписки для обновления.
        
    Returns:
        Tuple[Dict, int]: JSON-ответ с результатом операции.
    """
    data = request.get_json()
    
    # Валидация данных
    is_valid, errors = SubscriptionValidator.validate(data)
    
    if not is_valid:
        return jsonify({'errors': errors}), 400
    
    try:
        subscription = Subscription(
            service_name=data['service_name'],
            cost=float(data['cost']),
            payment_date=data['payment_date'],
            periodicity=data['periodicity']
        )
        
        updated = storage.update(subscription_id, subscription)
        
        if updated:
            return jsonify({'message': 'Подписка успешно обновлена'}), 200
        else:
            return jsonify({'errors': ['Подписка не найдена']}), 404
            
    except ValueError as e:
        return jsonify({'errors': [str(e)]}), 400


@api_blueprint.route('/api/subscriptions/<int:subscription_id>', methods=['DELETE'])
def delete_subscription(subscription_id: int) -> Tuple[Dict[str, Any], int]:
    """
    Удаляет подписку.
    
    Args:
        subscription_id (int): ID подписки для удаления.
        
    Returns:
        Tuple[Dict, int]: JSON-ответ с результатом удаления.
    """
    deleted = storage.delete(subscription_id)
    
    if deleted:
        return jsonify({'message': 'Подписка успешно удалена'}), 200
    else:
        return jsonify({'errors': ['Подписка не найдена']}), 404


@api_blueprint.route('/api/subscriptions/<int:subscription_id>', methods=['GET'])
def get_subscription(subscription_id: int) -> Tuple[Dict[str, Any], int]:
    """
    Возвращает информацию о конкретной подписке.
    
    Args:
        subscription_id (int): ID подписки.
        
    Returns:
        Tuple[Dict, int]: JSON с данными подписки или ошибкой.
    """
    subscriptions = storage.load_all()
    
    for sub in subscriptions:
        if sub.subscription_id == subscription_id:
            return jsonify(sub.to_dict()), 200
    
    return jsonify({'errors': ['Подписка не найдена']}), 404