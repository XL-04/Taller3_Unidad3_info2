import os
from pathlib import Path
import pandas as pd
import numpy as np
import pydicom
from pydicom.misc import is_dicom

class ProcesadorDICOM:
    def __init__(self, carpeta_dicom):
        self.carpeta = Path(carpeta_dicom)
        self.df = None

    def cargar_archivos(self):
        """Retorna lista de rutas absolutas a archivos que parecen DICOM (búsqueda recursiva)."""
        archivos = []
        if not self.carpeta.exists():
            raise FileNotFoundError(f"La carpeta {self.carpeta} no existe.")
        for root, dirs, files in os.walk(self.carpeta):
            for f in files:
                ruta = Path(root) / f
                try:
                    # Filtrado rápido: is_dicom si el archivo es local
                    if is_dicom(str(ruta)):
                        archivos.append(ruta)
                    else:
                        # verificación adicional
                        try:
                            _ = pydicom.dcmread(str(ruta), stop_before_pixels=True, force=False)
                            archivos.append(ruta)
                        except Exception:
                            # no es DICOM
                            pass
                except Exception:
                    # en caso de error al abrir el archivo, intentar leer como DICOM
                    try:
                        _ = pydicom.dcmread(str(ruta), stop_before_pixels=True)
                        archivos.append(ruta)
                    except Exception:
                        pass
        return archivos

    def extraer_y_analizar(self):
        datos = []
        archivos = self.cargar_archivos()
        print(f"Archivos detectados como DICOM (count): {len(archivos)}")
        for ruta in archivos:
            try:
                ds = pydicom.dcmread(str(ruta))
            except Exception as e:
                print(f"[WARN] No pude leer {ruta.name}: {e}")
                continue

            fila = {
                "RutaArchivo": str(ruta),
                "PacienteID": getattr(ds, "PatientID", None),
                "NombrePaciente": getattr(ds, "PatientName", None),
                "StudyInstanceUID": getattr(ds, "StudyInstanceUID", None),
                "StudyDescription": getattr(ds, "StudyDescription", None),
                "StudyDate": getattr(ds, "StudyDate", None),
                "Modality": getattr(ds, "Modality", None),
                "Rows": getattr(ds, "Rows", None),
                "Columns": getattr(ds, "Columns", None),
            }

            # Intensidad promedio (manejo robusto)
            intensidad = None
            try:
                if hasattr(ds, "pixel_array"):
                    arr = ds.pixel_array.astype(np.float64)
                    intensidad = float(np.mean(arr))
                else:
                    # Algunos DICOMs usan PixelData pero no exponen pixel_array hasta cierto decode
                    if "PixelData" in ds:
                        arr = pydicom.pixel_data_handlers.util.convert_color_space(ds.pixel_array, None, None) if hasattr(pydicom.pixel_data_handlers.util, 'convert_color_space') else ds.pixel_array
                        intensidad = float(np.mean(arr))
            except Exception as e:
                # no se puede obtener pixel array
                intensidad = None

            fila["IntensidadPromedio"] = intensidad
            datos.append(fila)

            # liberar DS explícitamente
            del ds

        self.df = pd.DataFrame(datos)
        return self.df

    def procesar(self):
        print("Cargando archivos...")
        df = self.extraer_y_analizar()
        print("Extrayendo metadatos...")
        print("Analizando imágenes...")
        if df is None or df.empty:
            print("[RESULTADO] DataFrame vacío — no se encontraron DICOMs válidos o hubo errores al leerlos.")
        else:
            print(f"[RESULTADO] DataFrame con {len(df)} filas y {len(df.columns)} columnas.")
        return df
