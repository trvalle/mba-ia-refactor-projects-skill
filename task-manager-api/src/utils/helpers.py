from datetime import datetime
import re
import uuid

# Constantes de validação
VALID_STATUSES = ['pending', 'in_progress', 'done', 'cancelled']
VALID_ROLES = ['user', 'admin', 'manager']
MAX_TITLE_LENGTH = 200
MIN_TITLE_LENGTH = 3
MIN_PASSWORD_LENGTH = 4
DEFAULT_PRIORITY = 3
DEFAULT_COLOR = '#000000'


def validate_email(email):
    """Validar formato de email."""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$'
    return bool(re.match(pattern, email))


def sanitize_string(s):
    """Remover espaços em branco de string."""
    if s:
        return s.strip()
    return s


def generate_id():
    """Gerar ID único usando UUID."""
    return str(uuid.uuid4())


def log_action(action, details=None):
    """Registrar uma ação com timestamp."""
    timestamp = datetime.utcnow()
    print(f"[{timestamp}] ACTION: {action}")
    if details:
        print(f"  DETAILS: {details}")


def parse_date(date_string):
    """Fazer parse de string de data em múltiplos formatos."""
    try:
        return datetime.strptime(date_string, '%Y-%m-%d')
    except (ValueError, TypeError):
        try:
            return datetime.strptime(date_string, '%d/%m/%Y')
        except (ValueError, TypeError):
            return None


def is_valid_color(color):
    """Validar formato de cor hexadecimal."""
    if not color:
        return False
    return len(color) == 7 and color[0] == '#'


def format_date(date_obj):
    """Formatar objeto de data para string."""
    if date_obj:
        return str(date_obj)
    return None


def calculate_percentage(part, total):
    """Calcular percentual com segurança contra divisão por zero."""
    if total == 0:
        return 0
    return round((part / total) * 100, 2)
