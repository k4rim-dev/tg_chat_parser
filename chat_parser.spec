from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs


root = Path(SPECPATH)
icon = root / "assets" / "chat-parser.ico"
analysis = Analysis(
    [str(root / "gui.py")],
    binaries=collect_dynamic_libs("ctranslate2"),
    datas=collect_data_files("faster_whisper") + [(str(icon), "assets")],
)
archive = PYZ(analysis.pure)
exe = EXE(
    archive, analysis.scripts, [], exclude_binaries=True,
    name="Telegram Chat Parser", icon=str(icon), console=False, upx=False,
)
bundle = COLLECT(
    exe, analysis.binaries, analysis.datas, name="Telegram Chat Parser", upx=False,
)
