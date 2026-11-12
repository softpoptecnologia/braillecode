import cv2
import json
import cv2.aruco as aruco

# ==========================================
# CONFIGURAÇÕES
# ==========================================

IMAGEM = "imagem.jpeg"
MAPA_BLOCOS = "blocos.json"

# ==========================================
# CARREGA MAPA DOS BLOCOS
# ==========================================

with open(MAPA_BLOCOS, "r", encoding="utf-8") as f:
    MAPA = json.load(f)

# ==========================================
# DETECÇÃO ARUCO
# ==========================================

img = cv2.imread(IMAGEM)
if img is None:
    raise Exception("Imagem não encontrada")

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
params = aruco.DetectorParameters()

corners, ids, _ = aruco.detectMarkers(gray, aruco_dict, parameters=params)

if ids is None:
    print("Nenhum bloco detectado")
    exit()

# ==========================================
# ORGANIZA BLOCOS POR POSIÇÃO
# ==========================================

blocos = []

for i, bloco_id in enumerate(ids):
    pts = corners[i][0]
    y_medio = pts[:, 1].mean()
    blocos.append((y_medio, str(bloco_id[0])))

blocos.sort()  # top → bottom

# ==========================================
# GERA CÓDIGO PYTHON
# ==========================================

codigo = []
indent = 0

for _, bloco_id in blocos:
    bloco = MAPA.get(bloco_id)

    if not bloco:
        continue

    tipo = bloco["tipo"]
    linha = bloco.get("codigo", "")

    if tipo == "else":
        indent -= 4

    codigo.append(" " * indent + linha)

    if tipo in ["if", "else"]:
        indent += 4

# ==========================================
# SAÍDA
# ==========================================

print("\n===== CÓDIGO PYTHON GERADO =====\n")
print("\n".join(codigo))
