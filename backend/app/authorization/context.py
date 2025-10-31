from flask_jwt_extended import get_jwt_identity, get_jwt
from typing import List

def get_user_roles() -> List[str]:
    current_user = get_jwt_identity()
    
    if hasattr(current_user, 'get'):
        roles = current_user.get('roles', [])
    else:
        jwt_data = get_jwt()
        roles = jwt_data.get('roles', [])
    
    return [roles] if isinstance(roles, str) else (roles or [])
