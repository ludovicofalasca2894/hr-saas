from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Azienda(models.Model):
    nome = models.CharField(max_length=255)
    partita_iva = models.CharField(max_length=20, blank=True, null=True)
    data_creazione = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Aziende"

    def __str__(self):
        return self.nome


class Dipendente(models.Model):
    azienda = models.ForeignKey(Azienda, on_delete=models.CASCADE)
    nome = models.CharField(max_length=100)
    cognome = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    data_assunzione = models.DateField()
    ruolo = models.CharField(max_length=100, default='Dipendente')
    ferie_residue = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)

    class Meta:
        verbose_name_plural = "Dipendenti"

    def __str__(self):
        return f"{self.nome} {self.cognome} ({self.azienda.nome})"


class Profilo(models.Model):
    RUOLO_CHOICES = [
        ('HR', 'HR / Amministratore'),
        ('Dipendente', 'Dipendente'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profilo')
    azienda = models.ForeignKey(Azienda, on_delete=models.CASCADE)
    dipendente = models.OneToOneField(
        Dipendente,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='profilo'
    )
    ruolo = models.CharField(max_length=20, choices=RUOLO_CHOICES, default='HR')

    class Meta:
        verbose_name_plural = "Profili"

    def __str__(self):
        return f"{self.user.username} - {self.azienda.nome}"


@receiver(post_save, sender=User)
def crea_profilo(sender, instance, created, **kwargs):
    if created:
        azienda_default, _ = Azienda.objects.get_or_create(nome="Azienda Demo")
        Profilo.objects.create(user=instance, azienda=azienda_default, ruolo='HR')


class RichiestaFerie(models.Model):
    STATO_CHOICES = [
        ('In attesa', 'In attesa'),
        ('Approvata', 'Approvata'),
        ('Rifiutata', 'Rifiutata'),
    ]

    dipendente = models.ForeignKey(Dipendente, on_delete=models.CASCADE)
    data_inizio = models.DateField()
    data_fine = models.DateField()
    stato = models.CharField(max_length=20, choices=STATO_CHOICES, default='In attesa')
    note = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Richieste Ferie"

    def __str__(self):
        return f"{self.dipendente} ({self.data_inizio} - {self.data_fine})"
