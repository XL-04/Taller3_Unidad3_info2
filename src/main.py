from procesador_dicom import ProcesadorDICOM
from pathlib import Path

def main():
    # carpeta donde está el archivo (src)
    encontrar = Path(__file__).resolve().parent
    data_dir = encontrar.parent / "data"

    print(f"Ruta data esperada: {data_dir}")  # para debug
    if not data_dir.exists():
        raise FileNotFoundError(f"No existe la carpeta de datos: {data_dir}")

    procesador = ProcesadorDICOM(str(data_dir))
    df = procesador.procesar()
    print(df)

    salida = encontrar.parent / "resultados.csv"
    df.to_csv(salida, index=False)
    print(f"\nMetadatos exportados en {salida}")

if __name__ == "__main__":
    main()
