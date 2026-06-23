"""
Модель данных подписки.
Определяет структуру и поведение объекта подписки.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Dict, Any
from dateutil.relativedelta import relativedelta


@dataclass
class Subscription:
    """
    Класс, представляющий подписку на сервис.
    
    Attributes:
        service_name (str): Название сервиса (например, Netflix, Spotify).
        cost (float): Стоимость подписки в рублях.
        payment_date (date): Дата следующего списания.
        periodicity (str): Периодичность списания ('monthly' или 'yearly').
        subscription_id (Optional[int]): Уникальный идентификатор подписки.
        created_at (Optional[datetime]): Дата и время создания записи.
    """
    
    service_name: str
    cost: float
    payment_date: date
    periodicity: str
    subscription_id: Optional[int] = None
    created_at: Optional[datetime] = field(default_factory=datetime.now)
    
    def __post_init__(self) -> None:
        """
        Валидация данных после инициализации.
        
        Raises:
            ValueError: Если periodicity не 'monthly' или 'yearly'.
            ValueError: Если стоимость отрицательная.
        """
        if self.periodicity not in ('monthly', 'yearly'):
            raise ValueError(
                f"Периодичность должна быть 'monthly' или 'yearly', "
                f"получено: {self.periodicity}"
            )
        
        if self.cost < 0:
            raise ValueError(f"Стоимость не может быть отрицательной: {self.cost}")
    
    def calculate_yearly_cost(self) -> float:
        """
        Рассчитывает годовую стоимость подписки.
        
        Для ежемесячных подписок умножает стоимость на 12.
        Для ежегодных возвращает стоимость как есть.
        
        Returns:
            float: Годовая стоимость подписки в рублях.
            
        Example:
            >>> sub = Subscription("Netflix", 599, date(2024, 1, 15), "monthly")
            >>> sub.calculate_yearly_cost()
            7188.0
        """
        if self.periodicity == 'monthly':
            return round(self.cost * 12, 2)
        return self.cost
    
    def calculate_monthly_equivalent(self) -> float:
        """
        Рассчитывает эквивалент ежемесячной стоимости.
        
        Для ежегодных подписок делит стоимость на 12.
        Для ежемесячных возвращает стоимость как есть.
        
        Returns:
            float: Эквивалент ежемесячной стоимости в рублях.
        """
        if self.periodicity == 'yearly':
            return round(self.cost / 12, 2)
        return self.cost
    
    def get_next_payment_date(self) -> date:
        """
        Определяет дату следующего списания.
        
        Если дата списания уже прошла, рассчитывает следующую
        в соответствии с периодичностью.
        
        Returns:
            date: Дата следующего списания.
        """
        today = date.today()
        next_date = self.payment_date
        
        if self.periodicity == 'monthly':
            while next_date <= today:
                next_date += relativedelta(months=1)
        else:  # yearly
            while next_date <= today:
                next_date += relativedelta(years=1)
        
        return next_date
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразует объект подписки в словарь для сериализации.
        
        Returns:
            Dict[str, Any]: Словарь с данными подписки.
        """
        return {
            'id': self.subscription_id,
            'service_name': self.service_name,
            'cost': self.cost,
            'payment_date': self.payment_date.isoformat() 
                if isinstance(self.payment_date, date) 
                else self.payment_date,
            'periodicity': self.periodicity,
            'yearly_cost': self.calculate_yearly_cost(),
            'monthly_equivalent': self.calculate_monthly_equivalent(),
            'next_payment': self.get_next_payment_date().isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Subscription':
        """
        Создает объект подписки из словаря.
        
        Args:
            data (Dict[str, Any]): Словарь с данными подписки.
            
        Returns:
            Subscription: Новый объект подписки.
        """
        payment_date = data.get('payment_date')
        if isinstance(payment_date, str):
            payment_date = datetime.strptime(payment_date, '%Y-%m-%d').date()
        
        return cls(
            subscription_id=data.get('id'),
            service_name=data['service_name'],
            cost=float(data['cost']),
            payment_date=payment_date,
            periodicity=data['periodicity']
        )