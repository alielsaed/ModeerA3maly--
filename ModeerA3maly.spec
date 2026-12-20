# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_all, collect_submodules

datas = []
binaries = []
hiddenimports = ['sqlite3']

def add_local_package(pkg_name):
    global datas, binaries, hiddenimports
    if not os.path.isdir(pkg_name):
        return
    try:
        hiddenimports += collect_submodules(pkg_name)
    except Exception:
        pass
    try:
        pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg_name)
        datas += pkg_datas
        binaries += pkg_binaries
        hiddenimports += pkg_hidden
    except Exception:
        pass

    for root, _, files in os.walk(pkg_name):
        for f in files:
            if f.endswith('.py') and f != '__init__.py':
                rel_path = os.path.join(root, f)[:-3]
                mod_name = rel_path.replace(os.sep, '.')
                hiddenimports.append(mod_name)

for pkg in ['database', 'services', 'ui', 'utils', 'reports']:
    add_local_package(pkg)

if os.path.isdir('assets'):
    datas.append(('assets', 'assets'))

hiddenimports = sorted(set(hiddenimports))

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ModeerA3maly',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='ModeerA3maly',
)
