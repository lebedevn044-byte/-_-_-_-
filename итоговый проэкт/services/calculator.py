"""
Модуль финансовых расчетов для подписок.
Выполняет вычисления общей стоимости и агрегацию данных.
"""

from typing import List, Dict, Any
from models.subscription import Subscription


class SubscriptionCalculator:
    """
    Калькулятор для расчета стоимости подписок.
    
    Предоставляет методы для вычисления общей месячной и годовой стоимости,
    а также агрегированной статистики по всем подпискам.
    """
    
    @staticmethod
    def calculate_monthly_total(subscriptions: List[Subscription]) -> float:
        """
        Рассчитывает общую сумму ежемесячных трат на все подписки.
        
        Для годовых подписок стоимость делится на 12 месяцев.
        
        Args:
            subscriptions (List[Subscription]): Список подписок.
            
        Returns:
            float: Общая сумма ежемесячных трат в рублях.
            
        Example:
            >>> subs = [
            ...     Subscription("Netflix", 599, date.today(), "monthly"),
            ...     Subscription("Spotify", 1200, date.today(), "yearly")
            ... ]
            >>> SubscriptionCalculator.calculate_monthly_total(subs)
            699.0
        """
        total: float = 0.0
        
        for sub in subscriptions:
            if sub.periodicity == 'monthly':
                total += sub.cost
            else:  # yearly
                total += sub.cost / 12
        
        return round(total, 2)
    
    @staticmethod
    def calculate_yearly_total(subscriptions: List[Subscription]) -> float:
        """
        Рассчитывает общую годовую стоимость всех подписок.
        
        Для ежемесячных подписок стоимость умножается на 12.
        
        Args:
            subscriptions (List[Subscription]): Список подписок.
            
        Returns:
            float: Общая годовая стоимость в рублях.
        """
        total: float = 0.0
        
        for sub in subscriptions:
            total += sub.calculate_yearly_cost()
        
        return round(total, 2)
    
    @staticmethod
    def get_statistics(subscriptions: List[Subscription]) -> Dict[str, Any]:
        """
        Формирует статистику по всем подпискам.
        
        Args:
            subscriptions (List[Subscription]): Список подписок.
            
        Returns:
            Dict[str, Any]: Словарь со статистикой:
                - total_subscriptions: общее количество подписок
                - monthly_total: общие траты в месяц
                - yearly_total: общие траты в год
                - monthly_count: количество ежемесячных подписок
                - yearly_count: количество ежегодных подписок
        """
        monthly_subs = [s for s in subscriptions if s.periodicity == 'monthly']
        yearly_subs = [s for s in subscriptions if s.periodicity == 'yearly']
        
        return {
            'total_subscriptions': len(subscriptions),
            'monthly_total': SubscriptionCalculator.calculate_monthly_total(
                subscriptions
            ),
            'yearly_total': SubscriptionCalculator.calculate_yearly_total(
                subscriptions
            ),
            'monthly_count': len(monthly_subs),
            'yearly_count': len(yearly_subs)
        }