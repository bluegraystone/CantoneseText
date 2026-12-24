"""Prepare CPU translation assets separately from application data."""
from pathlib import Path
import shutil
import tempfile
import ctranslate2
from huggingface_hub import snapshot_download

REVISIONS = {
    "zh-yue": "8a46298e97104c5f9aa86ce7732414c75b5a5f8e",
    "yue-zh": "a95db6fb13650100aad6a7ffe4e19e5751e6a910",
}

def main():
    root = Path(__file__).resolve().parent / "models"
    root.mkdir(exist_ok=True)
    for name, revision in REVISIONS.items():
        dest = root / name
        if dest.exists():
            print("Keeping existing directory", dest)
            continue
        source = Path(snapshot_download(
            repo_id="botisan-ai/mt5-translate-" + name,
            revision=revision,
            allow_patterns=["README.md", "config.json", "model.safetensors",
                            "special_tokens_map.json", "spiece.model", "tokenizer_config.json"],
        ))
        with tempfile.TemporaryDirectory(dir=root) as temp:
            out = Path(temp) / name
            ctranslate2.converters.TransformersConverter(str(source)).convert(
                str(out), quantization="int8")
            for f in ("spiece.model", "README.md"):
                shutil.copyfile(source / f, out / f)
            if not ctranslate2.contains_model(str(out)):
                raise RuntimeError("Incomplete translation model")
            out.rename(dest)
        print("Ready", name)

if __name__ == "__main__":
    main()
