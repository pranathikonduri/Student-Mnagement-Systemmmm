from django.core.validators import RegexValidator
from django.db import models


class Student(models.Model):
    student_name = models.CharField(max_length=100)
    roll_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(max_length=254)
    department = models.CharField(max_length=100)
    year = models.PositiveSmallIntegerField()
    course = models.CharField(max_length=100)
    phone_number = models.CharField(
        max_length=10,
        validators=[
            RegexValidator(
                regex=r'^[6-9][0-9]{9}$',
                message=(
                    'Please enter a valid 10-digit Indian mobile number '
                    'starting with 6, 7, 8, or 9.'
                ),
            )
        ],
    )

    def __str__(self):
        return f'{self.student_name} ({self.roll_number})'
