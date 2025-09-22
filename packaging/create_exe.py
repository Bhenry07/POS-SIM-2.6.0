import PyInstaller.__main__
import os
import shutil

# Get the current directory
curr_dir = os.path.dirname(os.path.abspath(__file__))

# Define the spec file content
spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['app\\\\main.py'],
    pathex=[],
    binaries=[
        ('app/services/bin/RTSP Helpers/mediamtx.exe', 'app/services/bin/RTSP Helpers'),
        ('app/services/bin/RTSP Helpers/ffmpeg.exe', 'app/services/bin/RTSP Helpers'),
    ],
    datas=[
        ('app/templates', 'app/templates'),
        ('app/static', 'app/static'),
    ],
    hiddenimports=[
        'uvicorn.logging',
        'uvicorn.loops',
        'uvicorn.loops.auto',
        'uvicorn.protocols',
        'uvicorn.protocols.http',
        'uvicorn.protocols.http.auto',
        'uvicorn.protocols.websockets',
        'uvicorn.protocols.websockets.auto',
        'uvicorn.lifespan',
        'uvicorn.lifespan.on',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='POS-Sim-UI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='POS-Sim-UI',
)
'''

def package_app():
    """Package the application using PyInstaller"""
    print("Starting packaging process...")
    
    # Create or update the spec file
    spec_path = os.path.join(curr_dir, 'POS-Sim-UI.spec')
    with open(spec_path, 'w') as f:
        f.write(spec_content)
    
    print("Created spec file...")
    
    # Run PyInstaller
    PyInstaller.__main__.run([
        'POS-Sim-UI.spec',
        '--clean',
    ])
    
    print("PyInstaller completed...")
    
    # Create dist structure
    dist_dir = os.path.join(curr_dir, 'dist', 'POS-Sim-UI')
    
    # Create default directories
    os.makedirs(os.path.join(dist_dir, 'data', 'outbox'), exist_ok=True)
    os.makedirs(os.path.join(dist_dir, 'data', 'outgoing'), exist_ok=True)
    os.makedirs(os.path.join(dist_dir, 'data', 'automation'), exist_ok=True)
    os.makedirs(os.path.join(dist_dir, 'videos'), exist_ok=True)
    
    # Create empty config files
    default_config = '''{
        "target_host": "127.0.0.1",
        "target_port": 1003,
        "protocol": "TCP",
        "message_format": "TEXT",
        "rate_tps": 5,
        "line_timestamp": "EPOCH",
        "history_retention": 5000,
        "site_id": "1",
        "terminal_id": "POS1",
        "operator": "101",
        "operator_name": "Operator",
        "profile_name": "",
        "target_proto": "TCP",
        "translator_compat": false,
        "terminals": []
    }'''
    
    with open(os.path.join(dist_dir, 'data', 'config.json'), 'w') as f:
        f.write(default_config)
    
    with open(os.path.join(dist_dir, 'data', 'automation', 'schedules.json'), 'w') as f:
        f.write('[]')
    
    with open(os.path.join(dist_dir, 'data', 'automation', 'tasks.json'), 'w') as f:
        f.write('[]')
    
    # Create startup script
    startup_script = '''@echo off
echo Starting POS-Sim-UI...
start "" "POS-Sim-UI.exe"
echo Opening web interface...
timeout /t 2 /nobreak > nul
start "" "http://localhost:8000"
'''
    
    with open(os.path.join(dist_dir, 'Start POS-Sim-UI.bat'), 'w') as f:
        f.write(startup_script)
    
    print("Created distribution structure...")
    print(f"\\nPackaging complete! Distribution available in: {dist_dir}")
    print("\\nTo run the application:")
    print("1. Copy the entire 'POS-Sim-UI' folder from the dist directory")
    print('2. Run "Start POS-Sim-UI.bat"')

if __name__ == '__main__':
    package_app()