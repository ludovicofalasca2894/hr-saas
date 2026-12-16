from pathlib import Path

p = Path('personale/templates/personale/dashboard.html')
s = p.read_text()
changed = []

IF = "{% if profilo.ruolo == 'HR' %}"
ENDIF = "{% endif %}"

def wrap(old, name):
    global s
    if old in s and IF + old not in s:
        s = s.replace(old, IF + old + ENDIF, 1)
        changed.append(name)

wrap('<a href="/gestione-ferie/" class="btn btn-warning btn-sm me-2">Gestione Ferie (HR)</a>', 'gestione-ferie')
wrap('<a href="/admin/" class="btn btn-outline-light btn-sm me-2">Admin</a>', 'admin')
wrap('<a href="/aggiungi-dipendente/" class="btn btn-success btn-sm">+ Aggiungi Dipendente</a>', 'aggiungi')
wrap('<a href="/modifica-dipendente/{{ dipendente.id }}/" class="btn btn-warning btn-sm me-1">Modifica</a><a href="/elimina-dipendente/{{ dipendente.id }}/" class="btn btn-danger btn-sm" onclick="return confirm(\'Sei sicuro di voler eliminare questo dipendente?\');">Elimina</a>', 'modifica/elimina')

if changed:
    p.write_text(s)
    print('PATCH OK:', ', '.join(changed))
else:
    print('Nessuna modifica (forse già patchato o stringhe non trovate)')
