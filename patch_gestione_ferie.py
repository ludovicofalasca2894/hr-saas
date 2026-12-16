import re
from pathlib import Path

p = Path('personale/views.py')
lines = p.read_text().splitlines()

# individua tutte le righe "def gestione_ferie(request):"
starts = [i for i, l in enumerate(lines) if re.match(r'^def\s+gestione_ferie\s*\(', l)]
print('def gestione_ferie trovate alle righe:', [s+1 for s in starts])

# trova confini funzione (fino alla prossima def/decoratore non indentato)
def func_end(start):
    for j in range(start+1, len(lines)):
        l = lines[j]
        if l and not l[0].isspace() and (l.startswith('def ') or l.startswith('@') or l.startswith('class ')):
            return j
    return len(lines)

inserts = []
for s in starts:
    e = func_end(s)
    block = '\n'.join(lines[s:e])
    if "ruolo != 'HR'" in block:
        print(f'SKIP: riga {s+1} già protetta')
        continue
    idx = None
    for k in range(s, e):
        if 'Profilo.objects' in lines[k] and 'request.user' in lines[k]:
            idx = k
            break
    if idx is None:
        print(f'WARN: riga profilo non trovata nella def a riga {s+1}')
        continue
    indent = len(lines[idx]) - len(lines[idx].lstrip())
    inserts.append((idx, indent))
    print(f'OK: patch alla def riga {s+1} (inserisco dopo riga {idx+1})')

for idx, indent in sorted(inserts, reverse=True):
    pad = ' ' * indent
    lines[idx+1:idx+1] = [
        pad + "if profilo.ruolo != 'HR':",
        pad + "    return redirect('dashboard')",
    ]

if inserts:
    p.write_text('\n'.join(lines) + '\n')
    print('PATCH APPLICATA a', len(inserts), 'definizioni')
else:
    print('Nessuna modifica applicata')
