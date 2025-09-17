import os
from pathlib import Path
from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True  # evita erro em arquivos incompletos

def convert_to_webp(
    input_folder: str,
    output_folder: str | None = None,
    quality: int = 85,
    overwrite: bool = False,
    recursive: bool = True,
):
    """
    Converte imagens JPG/JPEG/PNG para WEBP.

    - input_folder: pasta raiz com as imagens
    - output_folder: pasta de saída (None = mesma)
    - quality: qualidade (0-100)
    - overwrite: sobrescreve arquivos existentes se True
    - recursive: inclui subpastas se True
    """
    in_path = Path(input_folder)
    if not in_path.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {in_path}")

    if output_folder is None:
        out_root = in_path
    else:
        out_root = Path(output_folder)
        out_root.mkdir(parents=True, exist_ok=True)

    # extensões aceitas
    valid_exts = [".jpg", ".jpeg", ".png"]

    pattern = "**/*" if recursive else "*"
    candidates = [p for p in in_path.glob(pattern) if p.is_file() and p.suffix.lower() in valid_exts]

    total = len(candidates)
    converted = 0
    skipped = 0
    failed = []

    for src in candidates:
        rel = src.relative_to(in_path)
        dst_dir = out_root / rel.parent
        dst_dir.mkdir(parents=True, exist_ok=True)

        dst = dst_dir / (src.stem + ".webp")

        if dst.exists() and not overwrite:
            skipped += 1
            continue

        try:
            with Image.open(src) as img:
                # mantém canal alfa se houver, senão converte pra RGB
                if "A" in img.getbands():
                    img = img.convert("RGBA")
                else:
                    img = img.convert("RGB")

                img.save(dst, format="WEBP", quality=quality, method=6)

            converted += 1
            print(f"[OK] {src} -> {dst}")
        except Exception as e:
            failed.append((str(src), str(e)))
            print(f"[ERRO] {src} | {e}")

    # Resumo
    print("\n========== RESUMO ==========")
    print(f"Total encontrados (JPG/JPEG/PNG): {total}")
    print(f"Convertidos: {converted}")
    print(f"Pulados: {skipped}")
    print(f"Falhas: {len(failed)}")


# ===== Exemplo de uso =====
if __name__ == "__main__":
    convert_to_webp(
        input_folder="imagens_jpg",
        output_folder="imagens_webp",
        quality=85,
        overwrite=False,
        recursive=True,
    )
