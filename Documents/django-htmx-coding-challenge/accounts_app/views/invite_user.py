import logging
from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils.translation import gettext as _

from accounts_app.forms import InviteUserForm, EditUserForm
from accounts_app.models import UserInvitation

# Set up logger
logger = logging.getLogger(__name__)


class InviteUserView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        # This would be the view where the invited user can join.
        # Here we have to check if the provided token points to an invitation which is valid and not expired.
        ...
    
    def post(self, request, *args, **kwargs):
        form = InviteUserForm(request.POST)
        
        if form.is_valid():
            try:
                # We could further improve this here to first check if an invitation for this email already exists and is not expired
                UserInvitation.objects.filter(email=form.cleaned_data["email"]).delete()

                invitation = UserInvitation(email=form.cleaned_data["email"], invited_by=request.user)
                invitation.save()

                invitation.send_invitation_email()
                
                messages.success(request, _("Invitation sent successfully!"))
                logger.info(f"Invitation sent to {form.cleaned_data['email']} by {request.user}")
                return redirect("home")
            except Exception as e:
                logger.error(f"Error sending invitation: {str(e)}")
                messages.error(request, _("An error occurred while sending the invitation. Please try again."))
                return render(request, "accounts_app/profile.html", {
                    "form": EditUserForm(instance=request.user),
                    "invite_user_form": form
                })
        else:
            logger.warning(f"Invalid invite form submitted by {request.user}")
            # If the form is not valid, redirect back to the profile page with the form errors
            return render(request, "accounts_app/profile.html", {
                "form": EditUserForm(instance=request.user),
                "invite_user_form": form
            })