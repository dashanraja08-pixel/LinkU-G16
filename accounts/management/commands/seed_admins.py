from django.core.management.base import BaseCommand
from accounts.models import User

class Command(BaseCommand):
    help = 'Creates or upgrades team admin accounts'

    def handle(self, *args, **kwargs):
        admins = [
            {
                'username': 'cee',
                'email': 'sofea769@gmail.com',
                'first_name': 'Sofea',
                'last_name': 'Aliya',
                'student_id': '261FC260PY',
                'faculty': 'FCI',
                'password': '01b555bff2',
            },
            {
                'username': 'notvarftw',
                'email': 'arvaroun@gmail.com',
                'first_name': 'Varoun',
                'last_name': 'Rao',
                'student_id': '261FC260R4',
                'faculty': 'FCI',
                'password': 'var271420',
            },
            {
                'username': 'dashan',
                'email': 'dashanraja08@gmail.com',
                'first_name': 'Dashan',
                'last_name': 'Raja',
                'student_id': '261FC260MC',
                'faculty': 'FCI',
                'password': 'Alvin0!?',
            },
        ]

        for data in admins:
            user = User.objects.filter(email=data['email']).first()
            if user:
                user.username = data['username']
                user.first_name = data['first_name']
                user.last_name = data['last_name']
                user.student_id = data['student_id']
                user.faculty = data['faculty']
                user.is_staff = True
                user.is_superuser = True
                user.set_password(data['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Upgraded existing account to admin: {user.username}"))
            else:
                User.objects.create_superuser(
                    username=data['username'],
                    email=data['email'],
                    password=data['password'],
                    first_name=data['first_name'],
                    last_name=data['last_name'],
                    student_id=data['student_id'],
                    faculty=data['faculty'],
                )
                self.stdout.write(self.style.SUCCESS(f"Created new admin: {data['username']}"))
