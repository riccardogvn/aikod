# pyinstaller.spec
block_cipher = None

a = Analysis(
    ['api.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('static', 'static'),
        ('index.html', '.'),
        ('graph.html', '.'),
        ('models/clip-ViT-B32.pt', 'models')
    ],
    hiddenimports=['routes_build', 'io_loader', 'filtering', 'embed', 'utils'],
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter'],  # not needed
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='graph-tool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,   # set False if you want no console window
    icon='static/favicon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='graph-tool'
)
