from typing import List, Union, Dict, Set, Optional, Any
from collections import defaultdict

class RoleHierarchy:
    """
    Manages role hierarchies and provides role-based access control utilities.
    
    The hierarchy is defined as a dictionary where keys are roles and values are lists
    of roles that the key role inherits from.
    """
    
    def __init__(self, hierarchy: Dict[str, List[str]]):
        """
        Initialize with a role hierarchy definition.
        
        Args:
            hierarchy: Dictionary mapping roles to lists of their parent roles
        """
        self.hierarchy = hierarchy
        self._flattened_hierarchy = self._build_flattened_hierarchy()
    
    def _build_flattened_hierarchy(self) -> Dict[str, Set[str]]:
        """Build a flattened hierarchy with all inherited roles for each role."""
        flattened = {}
        
        def get_all_roles(role: str, visited: Optional[Set[str]] = None) -> Set[str]:
            if visited is None:
                visited = set()
                
            if role in visited:
                return set()
                
            visited.add(role)
            all_roles = {role}
            
            for parent_role in self.hierarchy.get(role, []):
                all_roles.update(get_all_roles(parent_role, visited))
                
            return all_roles
        
        for role in self.hierarchy:
            flattened[role] = get_all_roles(role)
            
        return flattened
    
    def get_inherited_roles(self, role: str) -> Set[str]:
        """Get all roles that the given role inherits from, including itself."""
        return self._flattened_hierarchy.get(role, {role})
    
    def get_all_roles(self) -> Set[str]:
        """Get all unique roles in the hierarchy."""
        return set(self.hierarchy.keys())
    
    def get_highest_role(self, roles: List[str]) -> Optional[str]:
        """
        Get the highest role from the given list based on the hierarchy.
        Returns None if no roles are provided or if roles is empty.
        """
        if not roles:
            return None
            
        # Find the role that is not inherited by any other role in the list
        for role in roles:
            inherited_roles = self.get_inherited_roles(role)
            if not any(r != role and role in self.get_inherited_roles(r) for r in roles):
                return role
                
        return roles[0]  # Fallback to first role if no clear hierarchy
    
    def has_any_role(self, user_roles: List[str], required_roles: List[str]) -> bool:
        """Check if user has any of the required roles, considering inheritance."""
        user_role_set = set()
        for role in user_roles:
            user_role_set.update(self.get_inherited_roles(role))
            
        return any(role in user_role_set for role in required_roles)
    
    def has_all_roles(self, user_roles: List[str], required_roles: List[str]) -> bool:
        """Check if user has all of the required roles, considering inheritance."""
        user_role_set = set()
        for role in user_roles:
            user_role_set.update(self.get_inherited_roles(role))
            
        return all(role in user_role_set for role in required_roles)


class AuthorizationPolicy:
    """
    Implements role-based access control with support for role hierarchies.
    
    The policy can be configured to require any or all of the specified roles,
    and it respects the role hierarchy when checking permissions.
    """
    
    def __init__(
        self, 
        required_roles: Union[str, List[str]], 
        require_all: bool = False,
        role_hierarchy: Optional[RoleHierarchy] = None
    ):
        """
        Initialize the authorization policy.
        
        Args:
            required_roles: Single role or list of roles that are required
            require_all: If True, user must have all specified roles. 
                       If False (default), user needs any one of the roles.
            role_hierarchy: Optional RoleHierarchy instance. If not provided, 
                          a default hierarchy will be used.
        """
        self.required_roles = [required_roles] if isinstance(required_roles, str) else required_roles
        self.require_all = require_all
        
        # Use provided hierarchy or create a default one
        if role_hierarchy is None:
            self.role_hierarchy = RoleHierarchy({
                'admin': [],
                'headteacher': ['teacher', 'student'],
                'teacher': ['student'],
                'student': []
            })
        else:
            self.role_hierarchy = role_hierarchy
    
    def is_authorized(self, user_roles: List[str]) -> bool:
        """
        Check if the user is authorized based on their roles.
        
        Args:
            user_roles: List of roles assigned to the user
            
        Returns:
            bool: True if authorized, False otherwise
        """
        if not user_roles:
            return False
            
        if self.require_all:
            return self.role_hierarchy.has_all_roles(user_roles, self.required_roles)
        else:
            return self.role_hierarchy.has_any_role(user_roles, self.required_roles)
