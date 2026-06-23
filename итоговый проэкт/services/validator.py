"""
Модуль валидации входных данных для подписок.
Проверяет корректность вводимых пользователем значений.
"""

from typing import Dict, Any, List, Tuple
from datetime import datetime


class SubscriptionValidator:
    """
    Валидатор данных подписки.
    
    Проверяет все поля подписки на соответствие требованиям
    и возвращает список ошибок, если данные некорректны.
    """
    
    ALLOWED_PERIODICITIES: List[str] = ['monthly', 'yearly']
    
    @classmethod
    def validate(cls, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Проверяет данные подписки на корректность.
        
        Args:
            data (Dict[str, Any]): Словарь с данными подписки:
                - service_name: название сервиса
                - cost: стоимость
                - payment_date: дата списания
                - periodicity: периодичность
                
        Returns:
            Tuple[bool, List[str]]: Кортеж (успех, список ошибок).
                Если ошибок нет, список пустой.
        """
        errors: List[str] = []
        
        # Проверка названия сервиса
        if 'service_name' not in data or not data['service_name']:
            errors.append('Название сервиса обязательно для заполнения')
        elif len(str(data['service_name'])) > 255:
            errors.append('Название сервиса не должно превышать 255 символов')
        
        # Проверка стоимости
        if 'cost' not in data:
            errors.append('Стоимость обязательна для заполнения')
        else:
            try:
                cost = float(data['cost'])
                if cost < 0:
                    errors.append('Стоимость не может быть отрицательной')
                elif cost > 1000000:
                    errors.append('Стоимость не может превышать 1 000 000 ₽')
            except (ValueError, TypeError):
                errors.append('Некорректное значение стоимости')
        
        # Проверка даты списания
        if 'payment_date' not in data or not data['payment_date']:
            errors.append('Дата списания обязательна для заполнения')
        else:
            try:
                datetime.strptime(str(data['payment_date']), '%Y-%m-%d')
            except ValueError:
                errors.append('Некорректный формат даты. Используйте ГГГГ-ММ-ДД')
        
        # Проверка периодичности
        if 'periodicity' not in data:
            errors.append('Периодичность обязательна для заполнения')
        elif data['periodicity'] not in cls.ALLOWED_PERIODICITIES:
            errors.append(
                f'Периодичность должна быть одной из: '
                f'{", ".join(cls.ALLOWED_PERIODICITIES)}'
            )
        
        return len(errors) == 0, errors