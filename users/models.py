from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    country = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    municipality = models.CharField(max_length=100, blank=True)

    ROLE_CHOICES = (
        ('productor', 'Productor'),
        ('tecnico', 'Técnico'),
        ('agricola', 'Agrícola'),
        ('estudiante', 'Estudiante'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)


    def __str__(self):
        return f'Perfil de {self.user.username}'
