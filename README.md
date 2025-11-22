# Taller Unidad 3 — Procesamiento de Imágenes Médicas en Formato DICOM

# Integrante: Lizeth Isaza Rivera

Este proyecto implementa un **procesador de archivos DICOM** en Python, cumpliendo todos los requisitos del Taller Unidad 3. El objetivo es cargar un conjunto de imágenes DICOM, extraer sus metadatos más importantes, analizar sus imágenes (píxeles) y estructurar los resultados en un archivo CSV.


## 1. Descripción del proyecto
Este proyecto implementa un sistema de procesamiento de imágenes médicas en formato **DICOM**, permitiendo:
- Cargar automáticamente todos los archivos DICOM desde un directorio.
- Validar cuáles archivos son DICOM reales.
- Extraer metadatos clínicos relevantes.
- Analizar la información de la imagen (matriz de píxeles).
- Calcular la **intensidad promedio** de cada imagen.
- Organizar resultados en un **DataFrame** y exportarlos a un archivo `CSV`.

Este sistema cumple todos los requisitos planteados en el Taller Unidad 3 e ilustra cómo Python puede apoyar flujos reales de trabajo en ingeniería biomédica.

---

## 2. ¿Por qué DICOM y HL7 son cruciales para la interoperabilidad en salud? ¿En qué se diferencian?
### DICOM
DICOM (*Digital Imaging and Communications in Medicine*):
- Es el estándar internacional para **almacenamiento, transmisión y visualización de imágenes médicas**.
- Contiene tanto la imagen como sus metadatos (ej. paciente, estudio, modalidad, fecha, parámetros técnicos).
- Permite que equipos de distintos fabricantes (GE, Siemens, Philips, etc.) puedan comunicarse.
- Es fundamental en radiología, cardiología, oncología, ecografía, etc.

### HL7
HL7 (*Health Level 7*) es un estándar orientado al **intercambio de información clínica y administrativa**, como:
- Datos de pacientes
- Signos vitales
- Órdenes médicas
- Resultados de laboratorio
- Historias clínicas electrónicas (HCE)

### Diferencia conceptual
| Característica| DICOM                    | HL7                                          |
|---------------|--------------------------|----------------------------------------------|
| Tipo de datos | Imágenes + metadatos     | Información clínica textual y estructurada   |
| Uso principal | Radiología, imagenología | Comunicación entre sistemas clínicos         |
| Contenido     | Pixel data + atributos   | Datos administrativos, clínicos y operativos |
| Nivel OSI     | Aplicación (imágenes)    | Aplicación (mensajería)                      |

### Importancia para la interoperabilidad
- **DICOM** permite que imágenes médicas se compartan entre sistemas de imágenes, PACS y hospitales.
- **HL7** permite que la información clínica del paciente viaje entre módulos del hospital.
- Juntos hacen posible una **historia clínica integral**, coherente y accesible en distintos sistemas.

---

## 3. Pregunta teórica
### ¿Qué relevancia clínica o de pre-procesamiento podría tener el análisis de la distribución de intensidades en una imagen médica?
El análisis de intensidades es fundamental porque:

#### Relevancia clínica:
- Permite identificar **tejidos con densidades características** (ej. hueso, músculo, grasa, lesiones hiperdensas o hipodensas).
- Ayuda a detectar **anomalías**, como tumores, hemorragias, calcificaciones o edema.
- Facilita la diferenciación entre estructuras anatómicas según su brillo/contraste.

#### Relevancia para el pre-procesamiento:
- Permite ajustar automáticamente **contraste, brillo y rango dinámico**.
- Se usa para **normalizar imágenes**, esencial en machine learning y análisis cuantitativo.
- Ayuda a identificar artefactos o regiones saturadas.
- Permite definir máscaras, umbrales o segmentaciones iniciales.

La intensidad es una de las características más básicas pero más útiles para comprender el contenido clínico de una imagen.

---

## 4. Dificultades encontradas y relevancia de Python
Durante el desarrollo se presentaron varios retos:

### ⚠ Dificultades
- Algunos archivos DICOM usaban **formatos de compresión avanzados** (JPEG2000, JPEG baseline, RLE), lo que requería instalar librerías adicionales para poder decodificar el `pixel_array`.
- Problemas iniciales con rutas relativas y el directorio de ejecución.
- Conflictos entre diferentes instalaciones de Python (Anaconda vs Microsoft Store).
- Necesidad de validar DICOMs corruptos o con campos vacíos.

### Importancia de Python en el análisis de datos médicos
Python facilitó enormemente el proyecto gracias a:
- **pydicom**: lectura de metadatos e imágenes DICOM.
- **numpy**: acceso y análisis rápido de matrices de píxeles.
- **pandas**: estructuración y exportación de información en formato tabular.
- **pylibjpeg / gdcm**: soporte para múltiples tipos de compresión.
- Ecosistema abierto, reproducible y extensible.

Python es hoy una herramienta clave en bioingeniería, radiología computacional, machine learning médico y procesamiento de imágenes.

---

## Estructura del Proyecto

```
TallerUnidad3/
│── data/                # Carpeta con archivos .dcm
│── src/
│   ├── main.py          # Script principal
│   ├── procesador_dicom.py  # Clase encargada del procesamiento
│
│── resultados.csv       # Archivo de salida generado
│── README.md            # Este archivo
│── requirements.txt     # Dependencias del proyecto
│── Instrucciones del taller.pdf
```

---

## Requerimientos del Taller y Dónde se Cumplen

### 1. **Implementar una función o método que reciba la ruta de un directorio**
**Archivo:** `src/main.py`
```python
ruta = os.path.join(os.path.dirname(__file__), "..", "data")
procesador = ProcesadorDICOM(ruta)
```
Aquí el usuario indica la carpeta `data` y se pasa al procesador.

También en la clase:
```python
def __init__(self, carpeta):
    self.carpeta = carpeta
```

---

### 2. **Cargar todos los archivos contenidos en el directorio recibido**
**Archivo:** `procesador_dicom.py`, método `cargar_archivos()`
```python
for archivo in os.listdir(self.carpeta):
    if archivo.endswith(".dcm"):
        self.archivos.append(os.path.join(self.carpeta, archivo))
```
Esto detecta automáticamente todos los DICOM.

---

### 3. **Identificar si un archivo es un DICOM válido**
**Archivo:** `procesador_dicom.py`, método `es_dicom()`
```python
pydicom.dcmread(ruta, stop_before_pixels=True)
```
Si se puede leer sin error, se considera válido.

---

### 4. **Extraer metadatos relevantes del archivo DICOM**
**Archivo:** `procesador_dicom.py`, método `extraer_metadatos()`
Se extraen:
- PatientID
- PatientName
- StudyInstanceUID
- StudyDescription
- StudyDate
- Modality
- Rows
- Columns

---

### 5. **Acceder a la matriz de píxeles y realizar un análisis básico**
**Archivo:** `procesador_dicom.py`, método `calcular_intensidad()`
```python
promedio = float(np.mean(ds.pixel_array))
```
Esto calcula la **intensidad promedio de los píxeles** por cada imagen.

---

### 6. **Estructurar la información en un DataFrame**
**Archivo:** `procesador_dicom.py`, método `procesar()`
```python
df = pd.DataFrame(datos)
```
Cada archivo genera una fila en el DataFrame.

---

### 7. **Exportar el DataFrame final a un archivo CSV**
**Archivo:** `main.py`
```python
df.to_csv("resultados.csv", index=False)
```
El archivo generado contiene:
- RutaArchivo
- PacienteID
- NombrePaciente
- StudyInstanceUID
- StudyDescription
- StudyDate
- Modality
- Rows
- Columns
- IntensidadPromedio

---

### 8. **Utilizar manejo de errores y excepciones**
Implementado en múltiples puntos, por ejemplo:
```python
try:
    ds = pydicom.dcmread(ruta)
except Exception:
    return None
```
Esto evita que errores en archivos dañados detengan el procesamiento.

---

## Ejecución del Proyecto

Desde la raíz del proyecto:

```bash
python src/main.py
```

El sistema mostrará:
```
Ruta data esperada: .../data
Cargando archivos...
Extrayendo metadatos...
Analizando imágenes...
[RESULTADO] DataFrame con X filas y 10 columnas.
Metadatos exportados en resultados.csv
```

El archivo `resultados.csv` aparecerá automáticamente en la carpeta principal del proyecto.

---

## Dependencias

Incluidas en `requirements.txt`:
- pydicom
- numpy
- pandas
- pylibjpeg
- pylibjpeg-libjpeg
- pylibjpeg-openjpeg
- python-gdcm

Instalación general:
```bash
pip install -r requirements.txt
```

---

# Este proyecto cumple con:
- Lectura de archivos DICOM
- Identificación y extracción de metadatos
- Análisis pixel a pixel
- Manejo de excepciones
- Generación de un CSV organizado

