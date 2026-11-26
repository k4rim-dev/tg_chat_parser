import sys
from pathlib import Path


MODELS = {"base": ("Быстрая", "148 МБ"), "medium": ("Точнее", "1,53 ГБ")}
DEFAULT_MODEL = "base"
APP_DIR = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent


def complete_model(path):
    files = ("config.json", "model.bin", "tokenizer.json")
    return all((path / name).is_file() and (path / name).stat().st_size for name in files) and any(
        file.is_file() and file.stat().st_size for file in path.glob("vocabulary.*")
    )


def installed_model(model):
    folders = (APP_DIR / "models", APP_DIR.parent / "mp3_transcriber_ru" / "models")
    for folder in folders:
        path = folder / "whisper" / model
        if complete_model(path):
            return path

    from huggingface_hub import try_to_load_from_cache

    cached = try_to_load_from_cache(f"Systran/faster-whisper-{model}", "model.bin")
    if isinstance(cached, str):
        path = Path(cached).parent
        if complete_model(path):
            return path
    return None


def model_path(model, offline=False):
    path = installed_model(model)
    if path is not None:
        return path
    if offline:
        raise FileNotFoundError(f"Модель {model} ещё не скачана.")

    from faster_whisper.utils import download_model

    path = Path(download_model(model, use_auth_token=False))
    if not complete_model(path):
        raise OSError(f"Не все файлы модели {model} удалось скачать.")
    return path
