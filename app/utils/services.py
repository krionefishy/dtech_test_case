import typing

if typing.TYPE_CHECKING:
    from app.api.app import Application


class Service:
    def __init__(self, app: "Application"):
        from app.services.user_service.user_service import UserService
        from app.services.payment_service.payment_service import PaymentService

        self.user_service = UserService(app)
        self.payment_service = PaymentService(app)


def setup_services(app: "Application") -> None:
    app.service = Service(app)