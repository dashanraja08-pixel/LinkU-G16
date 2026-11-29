from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import StudentRegistrationForm
from .models import StudentProfile

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            StudentProfile.objects.create(
                user=user,
                student_id=form.cleaned_data['student_id'],
                faculty=form.cleaned_data['faculty']
            )
            login(request, user)
            return redirect('dashboard')
    else:
        form = StudentRegistrationForm()
        
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def dashboard_view(request):
    return render(request, 'accounts/dashboard.html')
