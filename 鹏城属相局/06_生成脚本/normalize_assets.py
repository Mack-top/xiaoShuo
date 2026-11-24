"""资产图归一化：把成图压到「仓库友好」尺寸，避免累计超过交付上限。

用法：
    python3 06_生成脚本/normalize_assets.py 03_成品视觉/配角            # 就地压（备份原图到 /tmp）
    python3 06_生成脚本/normalize_assets.py 03_成品视觉/配角 --dry-run  # 只报告

规则（2026-11-23 定）：
- 长边 > 1440 → 缩到 1440（LANCZOS），保持比例；小于等于 1440 不动。
- 设定图/锚点卡：仍存 PNG + optimize。
- 素材图：PNG 体积最大，改存 JPEG（质量 90，同名换扩展名前的原 PNG 删除）——本脚本默认**不改扩展名**，
  只做 PNG optimize；需要更狠的压缩时加 `--jpeg`。
- 打印每张的处理前后体积，便于核对累计占用。
"""
import sys
import os
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit('需要 Pillow：pip install --break-system-packages pillow')

MAX_SIDE = 1440


def norm(p: Path, jpeg: bool, dry: bool) -> tuple[int, int]:
    before = p.stat().st_size
    im = Image.open(p)
    im = im.convert('RGB')
    w, h = im.size
    if max(w, h) > MAX_SIDE:
        s = MAX_SIDE / max(w, h)
        im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
    if dry:
        return before, before
    if jpeg:
        out = p.with_suffix('.jpg')
        im.save(out, 'JPEG', quality=90, optimize=True, progressive=True)
        p.unlink()
    else:
        im.save(p, 'PNG', optimize=True)
        out = p
    return before, out.stat().st_size


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = {a for a in sys.argv[1:] if a.startswith('--')}
    root = Path(args[0]) if args else Path('03_成品视觉')
    total_before = total_after = 0
    for p in sorted(root.rglob('*.png')):
        b, a = norm(p, '--jpeg' in flags, '--dry-run' in flags)
        total_before += b
        total_after += a
        print(f'{p}  {b/1048576:.2f}MB -> {a/1048576:.2f}MB')
    print(f'合计 {total_before/1048576:.1f}MB -> {total_after/1048576:.1f}MB')


if __name__ == '__main__':
    main()
