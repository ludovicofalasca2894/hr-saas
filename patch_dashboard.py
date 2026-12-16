from pathlib import Path

p = Path('personale/views.py')
s = p.read_text()
changed = []

# 1) Filtro dipendenti nella dashboard
old1 = "    dipendenti = Dipendente.objects.filter(azienda=azienda)\n"
new1 = (
    "    dipendenti = Dipendente.objects.filter(azienda=azienda)\n"
    "    if profilo.ruolo != 'HR':\n"
    "        if profilo.dipendente:\n"
    "            dipendenti = dipendenti.filter(id=profilo.dipendente.id)\n"
    "        else:\n"
    "            dipendenti = Dipendente.objects.none()\n"
)
if old1 in s and "dipendenti = dipendenti.filter(id=profilo.dipendente.id)" not in s:
    s = s.replace(old1, new1, 1)
    changed.append("filtro dipendenti")

# 2) POST dashboard: il Dipendente può richiedere ferie solo per se stesso
old2 = "        dipendente = Dipendente.objects.get(id=dipendente_id)\n"
new2 = (
    "        if profilo.ruolo != 'HR':\n"
    "            if not profilo.dipendente:\n"
    "                return redirect('dashboard')\n"
    "            dipendente = profilo.dipendente\n"
    "        else:\n"
    "            dipendente = Dipendente.objects.get(id=dipendente_id)\n"
)
if old2 in s and "dipendente = profilo.dipendente" not in s:
    s = s.replace(old2, new2, 1)
    changed.append("POST dipendente")

# 3) Filtro richieste nella dashboard
old3 = "    richieste = RichiestaFerie.objects.filter(dipendente__azienda=azienda).order_by('-id')\n"
new3 = (
    "    richieste = RichiestaFerie.objects.filter(dipendente__azienda=azienda).order_by('-id')\n"
    "    if profilo.ruolo != 'HR':\n"
    "        if profilo.dipendente:\n"
    "            richieste = richieste.filter(dipendente=profilo.dipendente)\n"
    "        else:\n"
    "            richieste = RichiestaFerie.objects.none()\n"
)
if old3 in s and "richieste = richieste.filter(dipendente=profilo.dipendente)" not in s:
    s = s.replace(old3, new3, 1)
    changed.append("filtro richieste")

# 4) Blocco HR su gestione_ferie (tutte le occorrenze)
old4 = "def gestione_ferie(request):\n    profilo = Profilo.objects.get(user=request.user)\n"
new4 = (
    "def gestione_ferie(request):\n"
    "    profilo = Profilo.objects.get(user=request.user)\n"
    "    if profilo.ruolo != 'HR':\n"
    "        return redirect('dashboard')\n"
)
cnt = s.count(old4)
if cnt and "def gestione_ferie(request):\n    profilo = Profilo.objects.get(user=request.user)\n    if profilo.ruolo != 'HR':" not in s:
    s = s.replace(old4, new4)
    changed.append(f"blocco HR gestione_ferie x{cnt}")

# 5) Passa il profilo al template (utile per nascondere i pulsanti HR)
old5 = "        'richieste': richieste,\n    }\n"
new5 = "        'richieste': richieste,\n        'profilo': profilo,\n    }\n"
if old5 in s and "'profilo': profilo" not in s:
    s = s.replace(old5, new5, 1)
    changed.append("profilo nel context")

if changed:
    p.write_text(s)
    print("PATCH OK:", ", ".join(changed))
else:
    print("Nessuna modifica (forse già patchato)")
