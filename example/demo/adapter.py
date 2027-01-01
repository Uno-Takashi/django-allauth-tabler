from allauth.account.adapter import DefaultAccountAdapter


class DemoAdapter(DefaultAccountAdapter):
    """Codes that are the same each time, for the tests and the pictures."""

    def generate_email_verification_code(self) -> str:
        return "ABC-DEF"

    generate_login_code = generate_password_reset_code = generate_email_verification_code
