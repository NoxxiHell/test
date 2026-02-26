# config.py
import json
import os
import platform
from pathlib import Path
from tkinter import messagebox
import openpyxl

# ============================================================
# COLORES CORPORATIVOS
# ============================================================
AZUL_MARINO = "#1a2b4c"
ROJO_APT    = "#c83232"
BLANCO      = "#ffffff"

# ============================================================
# FUNCIONES COMPARTIDAS
# ============================================================
def cargar_base_datos():
    """Lee la hoja 'basededatos' del Excel y devuelve un dict indexado por descripción"""
    rutas_excel = [
        "Programa\\FIG03-05 Orden de Fabricación.xlsx",
        "base_datos_apt.xlsx",
    ]
    for ruta in rutas_excel:
        if Path(ruta).exists():
            try:
                wb = openpyxl.load_workbook(ruta, data_only=True)
                ws = wb['basededatos']
                productos = {}
                for row in ws.iter_rows(min_row=2, values_only=True):
                    if not row[2]:
                        continue
                    descripcion = str(row[2]).strip()
                    productos[descripcion] = {
                        'clave': row[1] if row[1] else '',
                        'componentes': [],
                        'observaciones': str(row[25]).strip() if row[25] and str(row[25]) != '#VALUE!' else ''
                    }
                    for i in range(7):
                        base = 3 + (i * 3)
                        if base + 2 < len(row):
                            mat = row[base]; dim = row[base + 1]; pzas = row[base + 2]
                            if mat and str(mat).strip() not in ('-', '', 'None'):
                                productos[descripcion]['componentes'].append({
                                    'material':    str(mat).strip(),
                                    'dimensiones': str(dim).strip() if dim and str(dim) != '-' else '',
                                    'piezas_tira': str(pzas).strip() if pzas and str(pzas) not in ('-', 'None') else ''
                                })
                print(f"✓ Base de datos cargada: {len(productos)} productos desde '{ruta}'")
                return productos
            except Exception as e:
                print(f"Error leyendo {ruta}: {e}")
    print("⚠ No se encontró el Excel. Iniciando sin base de datos.")
    return {}

def abrir_archivo(path):
    if platform.system() == 'Windows':  os.startfile(path)
    elif platform.system() == 'Darwin': os.system(f'open "{path}"')
    else:                               os.system(f'xdg-open "{path}"')

def guardar_json(ruta, data):
    try:
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar: {e}")

def cargar_json(ruta):
    try:
        p = Path(ruta)
        if p.exists():
            with open(p, 'r', encoding='utf-8') as f:
                return json.load(f)
    except: pass
    return []