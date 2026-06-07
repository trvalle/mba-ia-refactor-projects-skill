import smtplib
from datetime import datetime
from flask import current_app


class NotificationService:
    """Serviço de notificações via email."""

    def __init__(self):
        self.notifications = []

    @staticmethod
    def send_email(to, subject, body):
        """Enviar email usando configurações da aplicação."""
        try:
            email_host = current_app.config.get('EMAIL_HOST')
            email_port = current_app.config.get('EMAIL_PORT')
            email_user = current_app.config.get('EMAIL_USER')
            email_password = current_app.config.get('EMAIL_PASSWORD')

            if not all([email_host, email_port, email_user, email_password]):
                raise ValueError("Configuração de email incompleta")

            server = smtplib.SMTP(email_host, email_port)
            server.starttls()
            server.login(email_user, email_password)
            message = f"Subject: {subject}\n\n{body}"
            server.sendmail(email_user, to, message)
            server.quit()
            print(f"Email enviado para {to}")
            return True
        except Exception as e:
            print(f"Erro ao enviar email: {str(e)}")
            return False

    def notify_task_assigned(self, user, task):
        """Notificar que uma tarefa foi atribuída."""
        subject = f"Nova task atribuída: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': datetime.utcnow()
        })

    def notify_task_overdue(self, user, task):
        """Notificar que uma tarefa está atrasada."""
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        """Obter notificações de um usuário."""
        return [n for n in self.notifications if n['user_id'] == user_id]
