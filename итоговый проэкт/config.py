"""
Модуль конфигурации приложения.
Содержит настройки подключения к хранилищу данных и параметры приложения.
"""

import os
from typing import Dict, Any


class Config:
    """
    Класс конфигурации приложения "Менеджер домашних подписок".
    
    Attributes:
        USE_DATABASE (bool): Флаг использования PostgreSQL вместо JSON файлов.
        DATABASE_CONFIG (Dict[str, Any]): Параметры подключения к PostgreSQL.
        JSON_FILE_PATH (str): Путь к JSON файлу для хранения данных.
        UPCOMING_DAYS (int): Количество дней для предупреждения о списаниях.
        DEBUG (bool): Режим отладки Flask.
    """
    
    # Выбор хранилища: True - PostgreSQL, False - JSON файлы
    USE_DATABASE: bool = False
    
    # Конфигурация PostgreSQL
    DATABASE_CONFIG: Dict[str, Any] = {
        'dbname': 'subscriptions_db',
        'user': 'postgres',
        'password': 'postgres',
        'host': 'localhost',
        'port': 5432
    }
    
    # Путь к JSON файлу с данными
    JSON_FILE_PATH: str = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), 
        'data', 
        'subscriptions.json'
    )
    
    # За сколько дней предупреждать о предстоящих списаниях
    UPCOMING_DAYS: int = 3
    
    # Режим отладки
    DEBUG: bool = True
    
    @classmethod
    def get_database_url(cls) -> str:
        """
        Формирует URL для подключения к PostgreSQL.
        
        Returns:
            str: Строка подключения к базе данных.
        """
        config = cls.DATABASE_CONFIG
        return (
            f"postgresql://{config['user']}:{config['password']}"
            f"@{config['host']}:{config['port']}/{config['dbname']}"
        )