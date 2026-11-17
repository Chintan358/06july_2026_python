from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    
    def has_permission(self, request, view):
        print(request.user.role.name)
        return request.user.is_active and request.user.role.name=='student'
    
    
class IsFaculty(BasePermission):
    
    def has_permission(self, request, view):
        return request.user.is_active and request.user.role.name=='faculty'