import typing

if typing.TYPE_CHECKING:
    from app.api.app import Application



class Store:
    def __init__(self, app: "Application"):
        #TODO добавить импорты аксессоров и подключить к app
        ...


        

    
def setup_store(app: "Application") -> None:
    app.store = Store(app)