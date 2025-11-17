#С помощью метакласса
class SingletonMeta(type):
    _instances={}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            instance=super().__call__(*args, **kwargs)
            cls._instances[cls]=instance
        return cls._instances[cls]

#Через __new__
class SingletonNew:
    _instance=None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance=super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, "_initialized"):
            self.settings={}
            self._initialized=True

#Через импорты
#Создаем класс в отдельном файле и импортирум его в любое место
class SingletonImport:
    def __init__(self):
        pass