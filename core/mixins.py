from django.contrib.auth.mixins import AccessMixin, LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages


class StaffRequiredMixin(LoginRequiredMixin, AccessMixin):
    """Allow only active staff users into the private backoffice."""

    permission_denied_message = "You do not have access to the staff backoffice."

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_active or not request.user.is_staff:
            messages.error(request, self.permission_denied_message)
            return redirect('login')
        return super().dispatch(request, *args, **kwargs)
