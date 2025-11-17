from datetime import datetime

class CreatedAtMeta(type):
    def __new__(cls, name, base, attrs):
        attrs['created_at']=datetime.now()
        return super().__new__(cls, name, base, attrs)

class MyCar(metaclass=CreatedAtMeta):
    def __init__(self, name):
        self.name=name
    def print_attrs(self):
        return dir(self.__class__)

mycar=MyCar("toyota soarer gz20")
print(f"Attributes: {mycar.print_attrs()}")
print(f"\nClass created at: {MyCar.created_at}")