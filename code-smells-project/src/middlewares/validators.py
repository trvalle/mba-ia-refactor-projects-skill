from flask import request, jsonify
from functools import wraps

def validate_json_body(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json:
            return jsonify({"erro": "Content-Type deve ser application/json"}), 400

        dados = request.get_json()
        if dados is None:
            return jsonify({"erro": "Body JSON obrigatório"}), 400

        return f(*args, **kwargs)

    return decorated_function

def validate_required_fields(campos):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            dados = request.get_json()
            for campo in campos:
                if campo not in dados or dados[campo] is None:
                    return jsonify({"erro": f"Campo obrigatório ausente: '{campo}'"}), 400
            return f(*args, **kwargs)
        return decorated_function
    return decorator
