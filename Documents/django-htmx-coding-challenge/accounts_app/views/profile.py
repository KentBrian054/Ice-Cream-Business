import logging
from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils.translation import gettext as _

from accounts_app.forms import EditUserForm, InviteUserForm
from accounts_app.models import UserInvitation

# Set up logger
logger = logging.getLogger(__name__)


class ProfileView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        return render(request, "accounts_app/profile.html", {
            "form": EditUserForm(instance=request.user), 
            "invite_user_form": InviteUserForm()
        })
    
    def post(self, request, *args, **kwargs):
        # Check if this is an invite user form submission
        if 'invite_form' in request.POST:
            # This is an invite user form submission
            invite_user_form = InviteUserForm(request.POST)
            
            if invite_user_form.is_valid():
                try:
                    # Check if an invitation for this email already exists and is not expired
                    UserInvitation.objects.filter(email=invite_user_form.cleaned_data["email"]).delete()

                    invitation = UserInvitation(email=invite_user_form.cleaned_data["email"], invited_by=request.user)
                    invitation.save()

                    invitation.send_invitation_email()
                    
                    messages.success(request, _("Invitation sent successfully!"))
                    logger.info(f"Invitation sent to {invite_user_form.cleaned_data['email']} by {request.user}")
                    return redirect("home")
                except Exception as e:
                    logger.error(f"Error sending invitation: {str(e)}")
                    messages.error(request, _("An error occurred while sending the invitation. Please try again."))
                    return render(request, "accounts_app/profile.html", {
                        "form": EditUserForm(instance=request.user),
                        "invite_user_form": invite_user_form
                    })
            else:
                logger.warning(f"Invalid invite form submitted by {request.user}")
                return render(request, "accounts_app/profile.html", {
                    "form": EditUserForm(instance=request.user),
                    "invite_user_form": invite_user_form
                })
        else:
            # This is a profile update form submission
            form = EditUserForm(request.POST, instance=request.user)
            
            if form.is_valid():
                try:
                    form.save()
                    messages.success(request, _("Profile updated successfully!"))
                    logger.info(f"Profile updated for user {request.user}")
                    return redirect("home")
                except Exception as e:
                    logger.error(f"Error updating profile for {request.user}: {str(e)}")
                    messages.error(request, _("An error occurred while updating your profile. Please try again."))
                    return render(request, "accounts_app/profile.html", {
                        "form": form, 
                        "invite_user_form": InviteUserForm()
                    })
            else:
                logger.warning(f"Invalid profile form submitted by {request.user}")
                messages.error(request, _("Please correct the errors below."))
                return render(request, "accounts_app/profile.html", {
                    "form": form, 
                    "invite_user_form": InviteUserForm()
                })