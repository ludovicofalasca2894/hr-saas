from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.core.mail import send_mail
from .models import Azienda, Profilo, Dipendente, RichiestaFerie

@login_required
def dashboard(request):
    profilo = Profilo.objects.get(user=request.user)
    azienda = profilo.azienda
    dipendenti = Dipendente.objects.filter(azienda=azienda)
    if profilo.ruolo != 'HR':
        if profilo.dipendente:
            dipendenti = dipendenti.filter(id=profilo.dipendente.id)
        else:
            dipendenti = Dipendente.objects.none()
    
    if request.method == 'POST':
        dipendente_id = request.POST.get('dipendente_id')
        data_inizio = request.POST.get('data_inizio')
        data_fine = request.POST.get('data_fine')
        note = request.POST.get('note')
        
        if profilo.ruolo != 'HR':
            if not profilo.dipendente:
                return redirect('dashboard')
            dipendente = profilo.dipendente
        else:
            dipendente = Dipendente.objects.get(id=dipendente_id)
        RichiestaFerie.objects.create(
            dipendente=dipendente,
            data_inizio=data_inizio,
            data_fine=data_fine,
            note=note
        )
        
        # INVIO EMAIL DI NOTIFICA AGLI HR DELL'AZIENDA
        destinatari = list(
            Profilo.objects.filter(azienda=azienda, ruolo='HR')
            .exclude(user__email='')
            .exclude(user__email__isnull=True)
            .values_list('user__email', flat=True)
        )
        if destinatari:
            send_mail(
                'Nuova richiesta di ferie su Solavyna',
                f'Il dipendente {dipendente.nome} {dipendente.cognome} ha richiesto ferie dal {data_inizio} al {data_fine}.',
                None,
                destinatari,
                fail_silently=True,
            )
        
        return redirect('dashboard')
    
    richieste = RichiestaFerie.objects.filter(dipendente__azienda=azienda).order_by('-id')
    if profilo.ruolo != 'HR':
        if profilo.dipendente:
            richieste = richieste.filter(dipendente=profilo.dipendente)
        else:
            richieste = RichiestaFerie.objects.none()
    
    context = {
        'azienda': azienda,
        'dipendenti': dipendenti,
        'richieste': richieste,
        'profilo': profilo,
    }
    return render(request, 'personale/dashboard.html', context)


@login_required
def gestione_ferie(request):
    # ... (il codice che già hai per la gestione ferie) ...
    # (Non toccare questa parte, lasciala com'è)
    profilo = Profilo.objects.get(user=request.user)
    if profilo.ruolo != 'HR':
        return redirect('dashboard')
    azienda = profilo.azienda
    
    richieste_in_attesa = RichiestaFerie.objects.filter(
        dipendente__azienda=azienda, 
        stato='In attesa'
    ).order_by('data_inizio')
    
    if request.method == 'POST':
        richiesta_id = request.POST.get('richiesta_id')
        azione = request.POST.get('azione')
        richiesta = RichiestaFerie.objects.get(id=richiesta_id)
        
        if azione == 'approva':
            richiesta.stato = 'Approvata'
            giorni = (richiesta.data_fine - richiesta.data_inizio).days + 1
            dipendente = richiesta.dipendente
            dipendente.ferie_residue -= giorni
            dipendente.save()
            richiesta.save()

            # Notifica email al dipendente
            send_mail(
                'La tua richiesta di ferie è stata APPROVATA',
                f"Ciao {dipendente.nome},\n\nla tua richiesta di ferie dal {richiesta.data_inizio.strftime('%d/%m/%Y')} al {richiesta.data_fine.strftime('%d/%m/%Y')} ({giorni} giorni) è stata APPROVATA.\n\nFerie residue aggiornate: {dipendente.ferie_residue} gg.\n\n— Solavyna HR",
                None,
                [dipendente.email],
                fail_silently=True,
            )
        elif azione == 'rifiuta':
            richiesta.stato = 'Rifiutata'
            richiesta.save()

            # Notifica email al dipendente
            dipendente = richiesta.dipendente
            send_mail(
                'La tua richiesta di ferie è stata RIFIUTATA',
                f"Ciao {dipendente.nome},\n\nla tua richiesta di ferie dal {richiesta.data_inizio.strftime('%d/%m/%Y')} al {richiesta.data_fine.strftime('%d/%m/%Y')} è stata RIFIUTATA.\n\nPer chiarimenti contatta il tuo HR.\n\n— Solavyna HR",
                None,
                [dipendente.email],
                fail_silently=True,
            )
        return redirect('gestione_ferie')
        
    context = {
        'azienda': azienda,
        'richieste': richieste_in_attesa
    }
    return render(request, 'personale/gestione_ferie.html', context)

# NUOVA FUNZIONE PER LA REGISTRAZIONE
def registrazione(request):
    from django.contrib.auth.models import User
    from django.db import transaction

    if request.method == 'POST':
        nome_azienda = (request.POST.get('nome_azienda') or '').strip()
        username = (request.POST.get('username') or '').strip()
        email = (request.POST.get('email') or '').strip()
        password = request.POST.get('password') or ''
        password2 = request.POST.get('password2') or ''

        errori = []
        if not nome_azienda:
            errori.append("Inserisci il nome dell'azienda.")
        if not username:
            errori.append("Inserisci uno username.")
        if not email or '@' not in email:
            errori.append("Inserisci un'email valida.")
        if len(password) < 8:
            errori.append("La password deve essere di almeno 8 caratteri.")
        if password != password2:
            errori.append("Le due password non coincidono.")
        if User.objects.filter(username=username).exists():
            errori.append("Questo username è già in uso.")
        if User.objects.filter(email=email).exists():
            errori.append("Questa email è già registrata.")

        if errori:
            return render(request, 'personale/registrazione.html', {'errori': errori, 'valori': request.POST})

        with transaction.atomic():
            azienda = Azienda.objects.create(nome=nome_azienda)
            user = User.objects.create_user(username=username, email=email, password=password)
            user.is_staff = False
            user.is_superuser = False
            user.save()

            profilo = Profilo.objects.get(user=user)
            profilo.azienda = azienda
            profilo.ruolo = 'HR'
            profilo.save()

        login(request, user)
        return redirect('dashboard')

    return render(request, 'personale/registrazione.html')

@login_required
def aggiungi_dipendente(request):
    profilo = Profilo.objects.get(user=request.user)
    if profilo.ruolo != 'HR':
        return redirect('dashboard')
    azienda = profilo.azienda
    
    if request.method == 'POST':
        nome = request.POST.get('nome')
        cognome = request.POST.get('cognome')
        email = request.POST.get('email')
        data_assunzione = request.POST.get('data_assunzione')
        ruolo = request.POST.get('ruolo')
        ferie_residue = request.POST.get('ferie_residue')
        
        Dipendente.objects.create(
            azienda=azienda,
            nome=nome,
            cognome=cognome,
            email=email,
            data_assunzione=data_assunzione,
            ruolo=ruolo,
            ferie_residue=ferie_residue
        )
        return redirect('dashboard')
        
    return render(request, 'personale/aggiungi_dipendente.html')

@login_required
def elimina_dipendente(request, dipendente_id):
    profilo = Profilo.objects.get(user=request.user)
    if profilo.ruolo != 'HR':
        return redirect('dashboard')
    azienda = profilo.azienda
    
    try:
        dipendente = Dipendente.objects.get(id=dipendente_id, azienda=azienda)
        dipendente.delete()
    except Dipendente.DoesNotExist:
        pass
        
    return redirect('dashboard')

@login_required
def modifica_dipendente(request, dipendente_id):
    profilo = Profilo.objects.get(user=request.user)
    if profilo.ruolo != 'HR':
        return redirect('dashboard')
    azienda = profilo.azienda
    
    # Recuperiamo il dipendente solo se appartiene all'azienda dell'utente
    try:
        dipendente = Dipendente.objects.get(id=dipendente_id, azienda=azienda)
    except Dipendente.DoesNotExist:
        return redirect('dashboard')
        
    if request.method == 'POST':
        dipendente.nome = request.POST.get('nome')
        dipendente.cognome = request.POST.get('cognome')
        dipendente.email = request.POST.get('email')
        dipendente.data_assunzione = request.POST.get('data_assunzione')
        dipendente.ruolo = request.POST.get('ruolo')
        dipendente.ferie_residue = request.POST.get('ferie_residue')
        dipendente.save()
        return redirect('dashboard')
        
    return render(request, 'personale/modifica_dipendente.html', {'dipendente': dipendente})


def logout_view(request):
    logout(request)
    return redirect('login')
