# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['pystray', 'PIL', 'keyboard', 'pyperclip', 'requests'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 只用到了网络和界面，这些是可选依赖被"顺手"带进来的大件，全都没用到
        'numpy',
        'cryptography',
        'yaml',
        'psutil',
        'olefile',
        'chardet',
        'setuptools',
        'packaging',
        'typing_extensions',
        # Pillow 只用来画图标（不读图片文件），解码器/色彩管理插件可去掉
        'PIL.AvifImagePlugin',
        'PIL._avif',
        'PIL.WebPImagePlugin',
        'PIL._webp',
        'PIL.ImageCms',
        'PIL.ImageCmsPlugin',
        'PIL._imagingcms',
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='翻译小助手',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
