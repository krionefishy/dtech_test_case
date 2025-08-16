import typing

if typing.TYPE_CHECKING:
    from app.api.app import Application



class Store:
    def __init__(self, app: "Application"):
        from app.repository.accessors.account_accessor import AccountAccessor
        from app.repository.accessors.payment_accessor import PaymentAccessor
        from app.repository.accessors.user_accessor import UserAccessor

        self.user_accessor = UserAccessor(app)
        self.payment_accessor = PaymentAccessor(app)
        self.account_accessor = AccountAccessor(app)

    
def setup_store(app: "Application") -> None:
    app.store = Store(app)