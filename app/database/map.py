from typing import Dict


# Маппинг типов работ, где ключи числа
WorkTypeMapInt: Dict[int, str] = {
    1: 'Backend',
    2: 'Frontend',
    3: 'Fullstack',
    4: 'Design',
    5: 'AppDev',
}

# Маппинг типов работ, где ключи строки
WorkTypeMapStr: Dict[str, int] = {
    'Backend': 1,
    'Frontend': 2,
    'Fullstack': 3,
    'Design': 4,
    'AppDev': 5,
}


# Выложить пост в тг
# Поставить телефон на зарядку
# Продолжить писать бота