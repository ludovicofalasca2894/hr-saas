import re
from pathlib import Path

path = Path('personale/views.py')
lines = path.read_text().splitlines()

targets = ['aggiungi_dipendente', 'elimina_dipendente', 'modifica_dipendente']

defs = []
for i, l in enumerate(lines):
    m = re.match(r'^def\s+(\w+)\s*\(', l)
    if m:
        defs.append((i, m.group(1)))
defs.append((len(lines), None))

inserts = []
for (start, name), (end, _) in zip(defs, defs[1:]):
    if name not in targets:
        continue
    block = '\n'.join(lines[start:end])
    if "ruolo != 'HR'" in block:
        print('SKIP (gia protetta):', name)
        continue
    idx = None
    for k in range(start, end):
        if 'profilo' in lines[k] and 'Profilo.objects' in lines[k] and 'request.user' in lines[k]:
            idx = k
            break
    if idx is None:
        print('WARN: riga profilo non trovata in', name)
        continue
    indent = len(lines[idx]) - len(lines[idx].lstrip())
    inserts.append((idx, indent))
    print('OK da patchare:', name, 'riga', idx+1)

for idx, indent in sorted(inserts, reverse=True):
    pad = ' ' * indent
    lines[idx+1:idx+1] = [
        pad + "if profilo.ruolo != 'HR':",
        pad + "    return redirect('dashboard')",
    ]

if inserts:
    path.write_text('\n'.join(lines) + '\n')
    print('PATCH APPLICATA a', len(inserts), 'funzioni')
else:
    print('Nessuna modifica applicata')
