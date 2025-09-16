import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from ..core.config import settings


class EmailService:
    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password
        self.email_from = settings.email_from

    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        is_html: bool = False
    ) -> bool:
        """Send email via SMTP."""
        if not all([self.smtp_host, self.smtp_user, self.smtp_password]):
            print(f"Email not configured, would send to {to}: {subject}")
            return True

        try:
            message = MIMEMultipart()
            message["From"] = self.email_from
            message["To"] = to
            message["Subject"] = subject

            if is_html:
                message.attach(MIMEText(body, "html"))
            else:
                message.attach(MIMEText(body, "plain"))

            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                start_tls=True,
                username=self.smtp_user,
                password=self.smtp_password,
            )
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    async def send_registration_confirmation(self, email: str, name: str) -> bool:
        """Send registration confirmation email."""
        subject = "Добро пожаловать в Decentrathon 4.0!"
        body = f"""
        Привет, {name}!

        Добро пожаловать в Decentrathon 4.0! Ваша регистрация прошла успешно.

        Теперь вы можете:
        - Создать команду или присоединиться к существующей
        - Подать заявку на участие
        - Следить за расписанием и анонсами

        Удачи на хакатоне!

        Команда Decentrathon 4.0
        """
        return await self.send_email(email, subject, body)

    async def send_team_invitation(self, email: str, team_name: str, invite_code: str) -> bool:
        """Send team invitation email."""
        subject = f"Приглашение в команду {team_name}"
        body = f"""
        Привет!

        Вас пригласили присоединиться к команде "{team_name}" на Decentrathon 4.0.

        Код приглашения: {invite_code}

        Используйте этот код для присоединения к команде в личном кабинете.

        Команда Decentrathon 4.0
        """
        return await self.send_email(email, subject, body)

    async def send_submission_confirmation(self, email: str, submission_title: str) -> bool:
        """Send submission confirmation email."""
        subject = "Заявка на участие принята"
        body = f"""
        Привет!

        Ваша заявка "{submission_title}" успешно подана на Decentrathon 4.0.

        Мы рассмотрим вашу заявку и свяжемся с вами в ближайшее время.

        Удачи!

        Команда Decentrathon 4.0
        """
        return await self.send_email(email, subject, body)


email_service = EmailService()

