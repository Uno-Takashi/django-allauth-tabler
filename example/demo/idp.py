from allauth.idp.oidc.adapter import DefaultOIDCAdapter

DEVICE_CODE = "BCDF-GHJK"


class DemoOIDCAdapter(DefaultOIDCAdapter):
    """The same code for a device each time."""

    def generate_user_code(self) -> str:
        return DEVICE_CODE
