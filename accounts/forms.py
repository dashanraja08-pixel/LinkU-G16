from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

FACULTY_CHOICES = [
    ('', 'Select your faculty...'),
    ('FCI', 'Faculty of Computing & Informatics (FCI)'),
    ('FIST', 'Faculty of Information Science & Technology (FIST)'),
    ('FOE', 'Faculty of Engineering (FOE)'),
    ('FET', 'Faculty of Engineering & Technology (FET)'),
    ('FCM', 'Faculty of Creative Multimedia (FCM)'),
    ('FCA', 'Faculty of Cinematic Arts (FCA)'),
    ('FOM', 'Faculty of Management (FOM)'),
    ('FOB', 'Faculty of Business (FOB)'),
    ('FOL', 'Faculty of Law (FOL)'),
    ('FAC', 'Faculty of Applied Communication (FAC)'),
]

class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    student_id = forms.CharField(max_length=20, required=True)
    faculty = forms.ChoiceField(choices=FACULTY_CHOICES, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'student_id', 'faculty', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email').lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_student_id(self):
        student_id = self.cleaned_data.get('student_id').upper()
        if User.objects.filter(student_id=student_id).exists():
            raise forms.ValidationError("This Student ID is already registered.")
        return student_id

class StudentLoginForm(AuthenticationForm):
    username = forms.CharField(label="Username or Email")

    def clean(self):
        username_or_email = self.cleaned_data.get('username')
        if username_or_email and '@' in username_or_email:
            user_obj = User.objects.filter(email=username_or_email.lower()).first()
            if user_obj:
                self.cleaned_data['username'] = user_obj.username
        return super().clean()
