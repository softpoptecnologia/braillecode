"""
Protótipo: foto de peças → pontos Braille → células Unicode → texto.

Pipeline:
  1. Cinza + CLAHE + top-hat (realça relevo/sombra dos pontos)
  2. Blob circular (SimpleBlobDetector / fallback contornos)
  3. Agrupa pontos em células 2x3 (distância mediana)
  4. Máscara de 6 bits → Unicode Braille → dicionário de comandos

Uso:
  python braille_detect.py
  python braille_detect.py imagem.jpeg
"""

from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

# Bits Unicode Braille (U+2800 + mask):
#  1 4
#  2 5
#  3 6
DOT_BITS = {
    (0, 0): 0x01,  # 1
    (1, 0): 0x02,  # 2
    (2, 0): 0x04,  # 3
    (0, 1): 0x08,  # 4
    (1, 1): 0x10,  # 5
    (2, 1): 0x20,  # 6
}

BRAILLE_WORDS = {
    "⠎⠞⠁⠗⠞": "start",
    "⠊⠋": "if",
    "⠑⠇⠎⠑": "else",
    "⠎⠁⠊⠙⠁": "saida",
    "⠎⠁⠊⠙": "saida",
    "⠁": "A",
    "⠃": "B",
    "⠉": "C",
    "⠙": "D",
    "⠑": "E",
    "⠋": "F",
    "⠛": "G",
    "⠓": "H",
    "⠊": "I",
    "⠚": "J",
    "⠅": "K",
    "⠇": "L",
    "⠍": "M",
    "⠝": "N",
    "⠕": "O",
    "⠏": "P",
    "⠟": "Q",
    "⠗": "R",
    "⠎": "S",
    "⠞": "T",
    "⠥": "U",
    "⠧": "V",
    "⠺": "W",
    "⠭": "X",
    "⠽": "Y",
    "⠵": "Z",
    "⠶": "=",
    "⠐⠨": "+",
    "⠨": "+",
    "⠐⠤": "-",
    "⠤": "-",
    "⠐⠦": ">",
    "⠦": ">",
    "⠐⠣": "<",
    "⠣": "<",
}


def enhance_dots(gray: np.ndarray) -> np.ndarray:
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    eq = clahe.apply(gray)
    # Top-hat / black-hat: realça pontos claros ou sombras escuras do relevo
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    tophat = cv2.morphologyEx(eq, cv2.MORPH_TOPHAT, kernel)
    blackhat = cv2.morphologyEx(eq, cv2.MORPH_BLACKHAT, kernel)
    # Combina os dois canais de realce
    mixed = cv2.addWeighted(tophat, 0.6, blackhat, 0.8, 0)
    return mixed


def detect_blobs(enhanced: np.ndarray, gray: np.ndarray) -> list[tuple[float, float, float]]:
    """Retorna lista (x, y, raio) — filtros apertados para pontos Braille."""
    h, w = gray.shape[:2]
    min_area = max(12, (w * h) * 0.000008)
    max_area = max(80, (w * h) * 0.00035)

    params = cv2.SimpleBlobDetector_Params()
    params.filterByColor = False
    params.filterByArea = True
    params.minArea = float(min_area)
    params.maxArea = float(max_area)
    params.filterByCircularity = True
    params.minCircularity = 0.65
    params.filterByInertia = True
    params.minInertiaRatio = 0.45
    params.filterByConvexity = True
    params.minConvexity = 0.7
    detector = cv2.SimpleBlobDetector_create(params)

    # Prefer black-hat / top-hat (relevo), evita tinta manuscrita grande
    blobs: list[tuple[float, float, float]] = []
    for channel in (enhanced, 255 - enhanced):
        # Threshold alto → só picos fortes
        _, thr = cv2.threshold(channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        keypoints = detector.detect(thr)
        for kp in keypoints:
            blobs.append((float(kp.pt[0]), float(kp.pt[1]), float(kp.size / 2)))

    blobs.sort(key=lambda b: (b[1], b[0]))
    unique: list[tuple[float, float, float]] = []
    for x, y, r in blobs:
        if any((x - ux) ** 2 + (y - uy) ** 2 < (max(r, ur) * 1.8) ** 2 for ux, uy, ur in unique):
            continue
        unique.append((x, y, r))

    if len(unique) < 3:
        return unique

    # Mantém raios coerentes (outliers de textura fora)
    radii = np.array([r for _, _, r in unique])
    med = float(np.median(radii))
    return [(x, y, r) for x, y, r in unique if 0.45 * med <= r <= 2.2 * med]


def median_nn_distance(points: list[tuple[float, float, float]]) -> float:
    if len(points) < 2:
        return 20.0
    dists = []
    for i, (x, y, _) in enumerate(points):
        best = 1e9
        for j, (x2, y2, _) in enumerate(points):
            if i == j:
                continue
            d = ((x - x2) ** 2 + (y - y2) ** 2) ** 0.5
            if d < best:
                best = d
        dists.append(best)
    return float(np.median(dists))


def cluster_cells(
    points: list[tuple[float, float, float]], pitch: float
) -> list[dict]:
    """Agrupa pontos próximos em células 2x3."""
    unused = set(range(len(points)))
    cells = []
    cell_radius = pitch * 2.4

    while unused:
        seed = min(unused, key=lambda i: (points[i][1], points[i][0]))
        # BFS de pontos dentro da janela de uma célula
        group = []
        queue = [seed]
        unused.discard(seed)
        while queue:
            i = queue.pop()
            group.append(i)
            x, y, _ = points[i]
            for j in list(unused):
                x2, y2, _ = points[j]
                if (x - x2) ** 2 + (y - y2) ** 2 <= cell_radius**2:
                    unused.discard(j)
                    queue.append(j)
            if len(group) >= 6:
                # limita; pontos extras ficam para próxima célula se longe
                break

        # Se o grupo ficou grande demais, pega os 6 mais próximos do canto TL
        xs = [points[i][0] for i in group]
        ys = [points[i][1] for i in group]
        min_x, min_y = min(xs), min(ys)
        group.sort(
            key=lambda i: (points[i][0] - min_x) ** 2 + (points[i][1] - min_y) ** 2
        )
        group = group[:6]

        cx = float(np.mean([points[i][0] for i in group]))
        cy = float(np.mean([points[i][1] for i in group]))
        cells.append({"indices": group, "cx": cx, "cy": cy})

    cells.sort(key=lambda c: (c["cy"], c["cx"]))
    return cells


def decode_cell(
    points: list[tuple[float, float, float]], indices: list[int], pitch: float
) -> str:
    xs = [points[i][0] for i in indices]
    ys = [points[i][1] for i in indices]
    min_x, min_y = min(xs), min(ys)
    # Normaliza para grade 2 colunas x 3 linhas
    mask = 0
    for i in indices:
        x, y, _ = points[i]
        col = 0 if (x - min_x) < pitch * 0.7 else 1
        # 3 faixas verticais
        rel_y = (y - min_y) / max(pitch * 2.2, 1e-3)
        if rel_y < 0.45:
            row = 0
        elif rel_y < 1.15:
            row = 1
        else:
            row = 2
        mask |= DOT_BITS.get((row, col), 0)
    return chr(0x2800 + mask)


def decode_sequence(cells_chars: list[str]) -> str:
    joined = "".join(cells_chars)
    # Tenta palavras longas primeiro
    for braille, text in sorted(BRAILLE_WORDS.items(), key=lambda kv: -len(kv[0])):
        if braille in joined:
            joined = joined.replace(braille, f" {text} ")
    # Letras restantes
    out = []
    for ch in joined:
        if ch in BRAILLE_WORDS:
            out.append(BRAILLE_WORDS[ch])
        elif ch == " ":
            out.append(" ")
        elif "\u2800" <= ch <= "\u28ff":
            out.append(ch)  # desconhecido
        else:
            out.append(ch)
    return " ".join("".join(out).split())


def process(path: Path) -> None:
    img = cv2.imread(str(path))
    if img is None:
        raise SystemExit(f"Não abriu: {path}")

    # Reduz se muito grande
    h, w = img.shape[:2]
    scale = 1200 / max(h, w) if max(h, w) > 1200 else 1.0
    if scale < 1:
        img = cv2.resize(img, (int(w * scale), int(h * scale)))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    enhanced = enhance_dots(gray)
    blobs = detect_blobs(enhanced, gray)
    print(f"Pontos candidatos: {len(blobs)}")

    if len(blobs) < 1:
        print("Nenhum ponto Braille detectado. Ajuste iluminação/ângulo.")
        return

    pitch = median_nn_distance(blobs)
    print(f"Passo estimado entre pontos: {pitch:.1f}px")

    cells = cluster_cells(blobs, pitch)
    print(f"Células candidatas: {len(cells)}")

    chars = []
    for c in cells:
        ch = decode_cell(blobs, c["indices"], pitch)
        chars.append(ch)
        print(f"  cell @ ({c['cx']:.0f},{c['cy']:.0f}) -> U+{ord(ch):04X}")

    # Agrupa células em linhas (mesmo Y)
    lines: list[list[str]] = []
    current: list[tuple[float, str]] = []
    last_y = None
    for c, ch in zip(cells, chars):
        if last_y is None or abs(c["cy"] - last_y) < pitch * 2.5:
            current.append((c["cx"], ch))
            last_y = c["cy"] if last_y is None else (last_y + c["cy"]) / 2
        else:
            current.sort()
            lines.append([t[1] for t in current])
            current = [(c["cx"], ch)]
            last_y = c["cy"]
    if current:
        current.sort()
        lines.append([t[1] for t in current])

    print("\n===== LINHAS BRAILLE =====")
    for i, line in enumerate(lines, 1):
        braille = "".join(line)
        text = decode_sequence(line)
        print(f"{i}. {braille}  →  {text}")

    # Debug visual
    debug = img.copy()
    for x, y, r in blobs:
        cv2.circle(debug, (int(x), int(y)), max(2, int(r)), (0, 255, 0), 2)
    for c in cells:
        cv2.circle(debug, (int(c["cx"]), int(c["cy"])), int(pitch * 1.8), (255, 0, 0), 1)
    out = path.with_name(path.stem + "_braille_debug.jpg")
    cv2.imwrite(str(out), debug)
    print(f"\nDebug salvo em: {out}")


if __name__ == "__main__":
    img_path = Path(sys.argv[1] if len(sys.argv) > 1 else "imagem.jpeg")
    process(img_path)
