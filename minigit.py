#!/usr/bin/env python3
import os, sys, json, hashlib, time, shutil

MINIGIT = '.minigit'
COMMITS = os.path.join(MINIGIT, 'commits')
OBJECTS = os.path.join(MINIGIT, 'objects')
INDEX = os.path.join(MINIGIT, 'index.json')
WORKDIR = 'repo'

def die(msg):
    print(msg)
    sys.exit(1)

def repo_exists():
    return os.path.isdir(MINIGIT)

def cmd_init():
    os.makedirs(COMMITS, exist_ok=True)
    os.makedirs(OBJECTS, exist_ok=True)
    if not os.path.exists(INDEX):
        with open(INDEX, 'w', encoding='utf-8') as f:
            json.dump([], f)
    print('Inicializado .minigit')

def load_index():
    if not os.path.exists(INDEX):
        return []
    with open(INDEX, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_index(lst):
    with open(INDEX, 'w', encoding='utf-8') as f:
        json.dump(lst, f, indent=2)

def cmd_add(path):
    if not repo_exists():
        die('No es un repositorio (.minigit). Ejecuta: minigit.py init')
    # normalize and ensure index stores relative paths inside repo
    cwd = os.path.abspath('.')
    abs_path = os.path.abspath(path)

    if not os.path.exists(abs_path):
        die('Archivo no encontrado: ' + path)

    idx = load_index()
    changed = False
    normalized = []
    for e in idx:
        try:
            if os.path.isabs(e):
                if e.startswith(cwd + os.path.sep) or e == cwd:
                    rel = os.path.relpath(e, cwd)
                    normalized.append(rel)
                    changed = True
                else:
                    normalized.append(e)
            else:
                normalized.append(e)
        except Exception:
            normalized.append(e)
    if changed:
        save_index(normalized)
        idx = normalized

    # Ensure WORKDIR exists
    workdir_path = os.path.join(cwd, WORKDIR)
    os.makedirs(workdir_path, exist_ok=True)

    base = os.path.basename(abs_path)
    dest = os.path.join(workdir_path, base)
    # If file already inside workdir, keep it
    if abs_path.startswith(os.path.abspath(workdir_path) + os.path.sep) or abs_path == os.path.abspath(workdir_path):
        # already in repo folder
        rel_path = os.path.relpath(abs_path, cwd)
    else:
        # If file is inside project but outside repo, move it into repo
        if abs_path.startswith(cwd + os.path.sep):
            # move (preserve metadata)
            if os.path.exists(dest):
                name, ext = os.path.splitext(base)
                i = 1
                while True:
                    newname = f"{name}_copy{i}{ext}"
                    dest = os.path.join(workdir_path, newname)
                    if not os.path.exists(dest):
                        base = newname
                        break
                    i += 1
            try:
                shutil.move(abs_path, dest)
                print('Archivo movido a repo como:', os.path.join(WORKDIR, os.path.basename(dest)))
            except Exception as e:
                die('Error moviendo archivo: ' + str(e))
        else:
            # file outside project: copy into repo
            if os.path.exists(dest):
                name, ext = os.path.splitext(base)
                i = 1
                while True:
                    newname = f"{name}_copy{i}{ext}"
                    dest = os.path.join(workdir_path, newname)
                    if not os.path.exists(dest):
                        base = newname
                        break
                    i += 1
            try:
                shutil.copy2(abs_path, dest)
                print('Archivo copiado al repositorio como:', os.path.join(WORKDIR, os.path.basename(dest)))
            except Exception as e:
                die('Error copiando archivo: ' + str(e))
        rel_path = os.path.relpath(dest, cwd)

    # remove any previous references to the same source file (absolute or relative)
    prev_rel = os.path.relpath(abs_path, cwd)
    idx = [e for e in idx if e not in (rel_path, prev_rel, abs_path)]
    if rel_path in idx:
        print('Ya en área de preparación:', rel_path)
        return
    idx.append(rel_path)
    save_index(idx)
    print('Añadido al área de preparación:', rel_path)

def write_object(data, filename):
    key = hashlib.sha1(data + filename.encode('utf-8') + str(time.time()).encode()).hexdigest()[:10]
    base = os.path.basename(filename).replace(os.path.sep, '_')
    obj_name = f"{base}__{key}"
    path = os.path.join(OBJECTS, obj_name)
    with open(path, 'wb') as f:
        f.write(data)
    return obj_name

def cmd_commit(message):
    if not repo_exists():
        die('No es un repositorio (.minigit). Ejecuta: minigit.py init')
    idx = load_index()
    if not idx:
        die('Área de preparación vacío. Usa: minigit.py add <archivo>')
    files = {}
    for p in idx:
        if not os.path.exists(p):
            print('Aviso: archivo no existe, se omite:', p)
            continue
        with open(p, 'rb') as f:
            data = f.read()
        obj = write_object(data, p)
        files[p] = obj
    commit_obj = {
        'msg': message,
        'date': time.strftime('%Y-%m-%d %H:%M:%S'),
        'files': files
    }
    cid = hashlib.sha1((message + commit_obj['date']).encode('utf-8')).hexdigest()[:7]
    commit_obj['id'] = cid
    with open(os.path.join(COMMITS, cid + '.json'), 'w', encoding='utf-8') as f:
        json.dump(commit_obj, f, indent=2, ensure_ascii=False)
    save_index([])
    print('Commit creado:', cid)

def cmd_restore(cid):
    if not repo_exists():
        die('No es un repositorio (.minigit). Ejecuta: minigit.py init')
    path = os.path.join(COMMITS, cid + '.json')
    if not os.path.exists(path):
        die('Commit no encontrado: ' + cid)
    with open(path, 'r', encoding='utf-8') as f:
        commit_obj = json.load(f)
    for fname, obj in commit_obj['files'].items():
        objpath = os.path.join(OBJECTS, obj)
        if not os.path.exists(objpath):
            print('Objeto faltante:', obj)
            continue
        d = open(objpath, 'rb').read()
        dstdir = os.path.dirname(fname)
        if dstdir and not os.path.exists(dstdir):
            os.makedirs(dstdir, exist_ok=True)
        with open(fname, 'wb') as out:
            out.write(d)
        print('Restaurado:', fname)
    print('Restore completado:', cid)

def cmd_status():
    # Muestra área de preparación y commits con archivos
    if not repo_exists():
        die('No es un repositorio (.minigit). Ejecuta: minigit.py init')
    idx = load_index()
    print('\nÁrea de preparación (index):')
    if not idx:
        print('  <vacío>')
    else:
        for p in idx:
            print('  -', p)

    print('\nCommits:')
    if not os.path.isdir(COMMITS):
        print('  <no hay commits>')
        return
    items = sorted(os.listdir(COMMITS))
    if not items:
        print('  <no hay commits>')
        return
    for f in items:
        try:
            with open(os.path.join(COMMITS, f), 'r', encoding='utf-8') as fh:
                c = json.load(fh)
        except Exception:
            continue
        cid = c.get('id', f.replace('.json',''))
        print(f"  - {cid}: {c.get('msg','(sin mensaje)')} ({c.get('date','')})")
        for fp, obj in c.get('files', {}).items():
            print('     ->', fp, '=>', obj)

def usage():
    print('Uso: minigit.py init|add <archivo>|commit <mensaje>|restore <id>')

def main(argv):
    if len(argv) < 2:
        usage(); return
    cmd = argv[1]
    if cmd == 'init':
        cmd_init()
    elif cmd == 'add' and len(argv) == 3:
        cmd_add(argv[2])
    elif cmd == 'commit' and len(argv) >= 3:
        msg = ' '.join(argv[2:])
        cmd_commit(msg)
    elif cmd == 'restore' and len(argv) == 3:
        cmd_restore(argv[2])
    elif cmd == 'status':
        cmd_status()
    else:
        usage()

if __name__ == '__main__':
    main(sys.argv)
