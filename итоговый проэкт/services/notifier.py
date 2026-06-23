"""
Модуль уведомлений о предстоящих списаниях.
Определяет подписки, которые будут списаны в ближайшее время.
"""

from typing import List
from datetime import date, timedelta
from models.subscription import Subscription


class PaymentNotifier:
    """
    Класс для определения предстоящих платежей по подпискам.
    
    Анализирует даты следующих списаний и выявляет те,
    которые произойдут в заданный промежуток времени.
    
    Attributes:
        upcoming_days (int): Количество дней для предупреждения.
    """
    
    def __init__(self, upcoming_days: int = 3):
        """
        Инициализирует уведомитель.
        
        Args:
            upcoming_days (int): За сколько дней предупреждать о списании.
        """
        self.upcoming_days: int = upcoming_days
    
    def get_upcoming_payments(
        self, 
        subscriptions: List[Subscription]
    ) -> List[Subscription]:
        """
        Возвращает список подписок, списание по которым произойдет
        в ближайшие N дней.
        
        Args:
            subscriptions (List[Subscription]): Список всех подписок.
            
        Returns:
            List[Subscription]: Подписки с ближайшим списанием.
        """
        today: date = date.today()
        deadline: date = today + timedelta(days=self.upcoming_days)
        upcoming: List[Subscription] = []
        
        for sub in subscriptions:
            next_payment: date = sub.get_next_payment_date()
            
            if today <= next_payment <= deadline:
                upcoming.append(sub)
        
        # Сортируем по дате списания
        upcoming.sort(key=lambda s: s.get_next_payment_date())
        
        return upcoming