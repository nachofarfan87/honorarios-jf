#!/usr/bin/env python3
"""Lee el valor del UMA del sitio del Colegio de Abogados de Jujuy y actualiza
uma.json si cambió. Pensado para correr en GitHub Actions (servidor: sin CORS)."""
import json
import re
import sys
import datetime
import pathlib
import urllib.request

SITE = "https://colabogadosjujuy.com.ar/"
UMA_JSON = pathlib.Path(__file__).resolve().parent.parent / "uma.json"


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; HonorariosJF/1.0; +https://nachofarfan87.github.io/honorarios-jf/)",
        "Accept": "text/html",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def parse_arg_number(s):
    s = re.sub(r"[^\d.,]", "", s)
    if not s:
        return None
    if "." in s and "," in s:        # 51.186,00 -> 51186.00
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:                   # coma decimal
        s = s.replace(",", ".")
    elif "." in s:                   # puntos = miles
        s = s.replace(".", "")
    try:
        return round(float(s))
    except ValueError:
        return None


def extract(html):
    text = re.sub(r"<[^>]+>", " ", html)   # quitar etiquetas -> texto plano
    m = re.search(r"UMA\s+([A-Za-zÁÉÍÓÚáéíóúÜüÑñ]+)?\s*\$\s*([\d.,]+)", text, re.I)
    if m:
        valor = parse_arg_number(m.group(2))
        if valor and valor > 1000:
            return (m.group(1) or "").strip(), valor
    return None


def main():
    try:
        html = fetch(SITE)
    except Exception as e:
        print(f"::warning::No se pudo leer el sitio del Colegio: {e}")
        return 0  # no fallamos el workflow; se conserva el último valor

    found = extract(html)
    if not found:
        print("::warning::No se encontró el valor del UMA en el sitio (sin cambios).")
        return 0

    mes, valor = found
    nuevo = {"mes": mes, "valor": valor, "actualizado": datetime.date.today().isoformat()}

    actual = {}
    if UMA_JSON.exists():
        try:
            actual = json.loads(UMA_JSON.read_text(encoding="utf-8"))
        except Exception:
            pass

    if actual.get("valor") == valor and str(actual.get("mes", "")).lower() == mes.lower():
        print(f"Sin cambios: {mes} ${valor}")
        return 0

    UMA_JSON.write_text(json.dumps(nuevo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Actualizado: {mes} ${valor}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
