"""
Модуль управления хранилищем данных.
Реализует паттерн Strategy для работы с разными типами хранилищ.
"""

import json
import os
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime, date

from .subscription import Subscription


class StorageManager(ABC):
    """Абстрактный класс для управления хранилищем данных подписок."""
    
    @abstractmethod
    def load_all(self) -> List[Subscription]:
        """
        Загружает все подписки из хранилища.
        
        Returns:
            List[Subscription]: Список всех подписок.
        """
        pass
    
    @abstractmethod
    def save(self, subscription: Subscription) -> Subscription:
        """
        Сохраняет подписку в хранилище.
        
        Args:
            subscription (Subscription): Объект подписки для сохранения.
            
        Returns:
            Subscription: Сохраненная подписка с присвоенным ID.
        """
        pass
    
    @abstractmethod
    def update(self, subscription_id: int, subscription: Subscription) -> bool:
        """
        Обновляет существующую подписку.
        
        Args:
            subscription_id (int): ID обновляемой подписки.
            subscription (Subscription): Новые данные подписки.
            
        Returns:
            bool: True если обновление успешно, иначе False.
        """
        pass
    
    @abstractmethod
    def delete(self, subscription_id: int) -> bool:
        """
        Удаляет подписку из хранилища.
        
        Args:
            subscription_id (int): ID удаляемой подписки.
            
        Returns:
            bool: True если удаление успешно, иначе False.
        """
        pass


class JsonStorage(StorageManager):
    """
    Реализация хранилища на основе JSON файла.
    
    Attributes:
        file_path (str): Путь к JSON файлу с данными.
    """
    
    def __init__(self, file_path: str):
        """
        Инициализирует JSON хранилище.
        
        Args:
            file_path (str): Путь к файлу для хранения данных.
        """
        self.file_path = file_path
        self._ensure_file_exists()
    
    def _ensure_file_exists(self) -> None:
        """Создает файл и директорию, если они не существуют."""
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            self._save_to_file([])
    
    def _load_from_file(self) -> List[Dict[str, Any]]:
        """
        Загружает данные из JSON файла.
        
        Returns:
            List[Dict[str, Any]]: Список словарей с данными подписок.
        """
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _save_to_file(self, data: List[Dict[str, Any]]) -> None:
        """
        Сохраняет данные в JSON файл.
        
        Args:
            data (List[Dict[str, Any]]): Данные для сохранения.
        """
        with open(self.file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
    
    def load_all(self) -> List[Subscription]:
        """
        Загружает все подписки из JSON файла.
        
        Returns:
            List[Subscription]: Список объектов подписок.
        """
        raw_data = self._load_from_file()
        return [Subscription.from_dict(item) for item in raw_data]
    
    def save(self, subscription: Subscription) -> Subscription:
        """
        Сохраняет новую подписку в JSON файл.
        
        Args:
            subscription (Subscription): Подписка для сохранения.
            
        Returns:
            Subscription: Сохраненная подписка с ID.
        """
        data = self._load_from_file()
        new_id = max([item.get('id', 0) for item in data], default=0) + 1
        
        subscription.subscription_id = new_id
        subscription.created_at = datetime.now()
        
        subscription_dict = subscription.to_dict()
        subscription_dict['id'] = new_id
        data.append(subscription_dict)
        
        self._save_to_file(data)
        return subscription
    
    def update(self, subscription_id: int, subscription: Subscription) -> bool:
        """
        Обновляет подписку в JSON файле.
        
        Args:
            subscription_id (int): ID обновляемой подписки.
            subscription (Subscription): Новые данные.
            
        Returns:
            bool: True если обновление успешно.
        """
        data = self._load_from_file()
        
        for item in data:
            if item.get('id') == subscription_id:
                item.update({
                    'service_name': subscription.service_name,
                    'cost': subscription.cost,
                    'payment_date': subscription.payment_date.isoformat()
                        if isinstance(subscription.payment_date, date)
                        else subscription.payment_date,
                    'periodicity': subscription.periodicity
                })
                self._save_to_file(data)
                return True
        
        return False
    
    def delete(self, subscription_id: int) -> bool:
        """
        Удаляет подписку из JSON файла.
        
        Args:
            subscription_id (int): ID удаляемой подписки.
            
        Returns:
            bool: True если удаление успешно.
        """
        data = self._load_from_file()
        filtered_data = [item for item in data if item.get('id') != subscription_id]
        
        if len(filtered_data) < len(data):
            self._save_to_file(filtered_data)
            return True
        
        return False


class DatabaseStorage(StorageManager):
    """
    Реализация хранилища на основе PostgreSQL.
    
    Attributes:
        db_url (str): URL подключения к базе данных.
    """
    
    def __init__(self, db_url: str):
        """
        Инициализирует подключение к базе данных.
        
        Args:
            db_url (str): Строка подключения к PostgreSQL.
        """
        self.db_url = db_url
        self._init_db()
    
    def _get_connection(self):
        """Создает подключение к базе данных."""
        import psycopg2
        return psycopg2.connect(self.db_url)
    
    def _init_db(self) -> None:
        """Инициализирует структуру базы данных."""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute('''
            CREATE TABLE IF NOT EXISTS subscriptions (
                id SERIAL PRIMARY KEY,
                service_name VARCHAR(255) NOT NULL,
                cost DECIMAL(10, 2) NOT NULL,
                payment_date DATE NOT NULL,
                periodicity VARCHAR(10) NOT NULL 
                    CHECK (periodicity IN ('monthly', 'yearly')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        cur.close()
        conn.close()
    
    def load_all(self) -> List[Subscription]:
        """Загружает все подписки из базы данных."""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute('SELECT * FROM subscriptions ORDER BY payment_date')
        rows = cur.fetchall()
        
        subscriptions = []
        for row in rows:
            sub = Subscription(
                subscription_id=row[0],
                service_name=row[1],
                cost=float(row[2]),
                payment_date=row[3],
                periodicity=row[4],
                created_at=row[5]
            )
            subscriptions.append(sub)
        
        cur.close()
        conn.close()
        return subscriptions
    
    def save(self, subscription: Subscription) -> Subscription:
        """Сохраняет новую подписку в базу данных."""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute(
            '''
            INSERT INTO subscriptions (service_name, cost, payment_date, periodicity)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            ''',
            (
                subscription.service_name,
                subscription.cost,
                subscription.payment_date,
                subscription.periodicity
            )
        )
        
        subscription.subscription_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        
        return subscription
    
    def update(self, subscription_id: int, subscription: Subscription) -> bool:
        """Обновляет подписку в базе данных."""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute(
            '''
            UPDATE subscriptions 
            SET service_name = %s, cost = %s, payment_date = %s, periodicity = %s
            WHERE id = %s
            ''',
            (
                subscription.service_name,
                subscription.cost,
                subscription.payment_date,
                subscription.periodicity,
                subscription_id
            )
        )
        
        updated = cur.rowcount > 0
        conn.commit()
        cur.close()
        conn.close()
        
        return updated
    
    def delete(self, subscription_id: int) -> bool:
        """Удаляет подписку из базы данных."""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute('DELETE FROM subscriptions WHERE id = %s', (subscription_id,))
        
        deleted = cur.rowcount > 0
        conn.commit()
        cur.close()
        conn.close()
        
        return deleted