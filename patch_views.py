import re
from pathlib import Path

path = Path('personale/views.py')
lines = path.read_text().splitlines()

def func_range(lines, name):
    start = None
    pat = re.compile(r'^def\s+' + re.escape(name) + r'\s*\(')
    for i, l in enumerate(lines):
        if pat.match(l):
            start = i
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        l = lines[j]
        if l and not l[0].isspace() and (l.startswith('def ') or l.startswith('@') or l.startswith('class ')):
            end = j
            break
    return start, end

patched = []
for fname in ['aggiungi_dipendente', 'elimina_dipendente', 'modifica_dipendente']:
    rng = func_range(lines, fname)
    if rng is None:
        print(f'WARN: funzione {fname} non trovata')
        continue
    start, end = rng
    block = '\n'.join(lines[start:end])
    if "profilo.ruolo != 'HR'" in block:
        print(f'SKIP: {fname} gia protetta')
        continue
    idx = None
    for k in range(start, end):
        l = lines[k]
        if l.strip().startswith('#'):
            continue
        if 'profilo' in l and 'Profilo.objects' in l and 'request.user' in l and '=' in l:
            idx = k
            break
    if idx is None:
        print(f'WARN: riga profilo non trovata in {fname}')
        continue
    indent = len(lines[idx]) - len(lines[idx].lstrip(' '))
    pad = ' ' * indent
    lines[idx+1:idx+1] = [
        pad + "if profilo.ruolo != 'HR':",
        pad + "    return redirect('dashboard')",
    ]
    patched.append(fname)

if patched:
    path.write_text('\n'.join(lines) + '\n')
    print('PATCH OK:', ', '.join(patched))
else:
    print('Nessuna modifica applicata')
