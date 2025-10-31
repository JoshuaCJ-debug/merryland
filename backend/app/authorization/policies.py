from typing import List, Union

class AuthorizationPolicy:
    def __init__(self, required_roles: Union[str, List[str]]):
        self.required_roles = [required_roles] if isinstance(required_roles, str) else required_roles
    
    def is_authorized(self, user_roles: List[str]) -> bool:
        return any(role in self.required_roles for role in user_roles)
