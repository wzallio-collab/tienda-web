import csv
import json
import requests
import os

# 📂 ARCHIVOS
csv_file = "productos_orijen.csv"
json_file = "orijen.json"
carpeta_imagenes = "imagenes/orijen"

# 📁 Crear carpeta si no existe
os.makedirs(carpeta_imagenes, exist_ok=True)

# 🔧 LIMPIAR URL IMAGEN
def limpiar_imagen(url):
    if not url:
        return ""

    # Arreglar URLs duplicadas
    if "http" in url:
        partes = url.split("http")
        url = "http" + partes[-1]

    # Quitar parámetros tipo ?width=...
    url = url.split("?")[0]

    # Quitar cosas raras tipo [1]
    url = url.split("[")[0]

    return url.strip()

# 📥 DESCARGAR IMAGEN
def descargar_imagen(url, nombre_archivo):
    if not url:
        return ""

    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200 and len(response.content) > 1000:
            ruta = os.path.join(carpeta_imagenes, nombre_archivo)

            with open(ruta, "wb") as f:
                f.write(response.content)

            return ruta.replace("\\", "/")
        else:
            print("❌ Imagen bloqueada:", url)
            return ""

    except Exception as e:
        print("❌ Error imagen:", e)
        return ""

# 🧠 DETECTAR VARIANTES (opcional básico)
def crear_variantes(precio_texto):
    # Si viene rango tipo 20€-50€
    if "-" in precio_texto:
        partes = precio_texto.split("-")
        return [
            { "unidad": "Formato pequeño", "precio": partes[0].strip() },
            { "unidad": "Formato grande", "precio": partes[1].strip() }
        ]
    else:
        return []

# 🚀 PROCESAR CSV
productos = []

with open(csv_file, encoding="latin-1") as f:
    sample = f.read(1024)
    f.seek(0)

    dialect = csv.Sniffer().sniff(sample)
    reader = csv.DictReader(f, delimiter=dialect.delimiter)

    print("COLUMNAS DETECTADAS:", reader.fieldnames)

    for i, row in enumerate(reader):
        try:
            nombre = row.get("Nombre del Producto", "").strip()
            precio = row.get("Precio (EUR)", "").strip()
            url_imagen = limpiar_imagen(row.get("Imagen del Producto", ""))

            nombre_archivo = f"producto_{i}.jpg"
            ruta_local = descargar_imagen(url_imagen, nombre_archivo)

            if not ruta_local:
                ruta_local = "imagenes/default.jpg"

            producto = {
                "nombre": nombre,
                "imagen": ruta_local,
                "url": row.get("URL del Producto", "").strip()
            }

            # 👉 Si hay rango de precio → crear variantes
            variantes = crear_variantes(precio)

            if variantes:
                producto["variantes"] = variantes
            else:
                producto["precio"] = precio

            productos.append(producto)

            print(f"✅ {nombre}")

        except Exception as e:
            print("❌ Error en fila:", e)

# 💾 GUARDAR JSON
with open(json_file, "w", encoding="utf-8") as f:
    json.dump(productos, f, indent=2, ensure_ascii=False)

print("🔥 orijen.json + imágenes listos")