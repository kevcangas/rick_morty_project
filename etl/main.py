import requests
import pandas as pd
import boto3
import os
import io

# Configuración obtenida de variables de entorno (Docker)
AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
S3_ENDPOINT = os.getenv('S3_ENDPOINT_URL')
BUCKET_NAME = "rick-morty-lake"

def get_s3_client():
    """Inicializa el cliente boto3 para MinIO"""
    return boto3.client(
        's3',
        aws_access_key_id=AWS_ACCESS_KEY,
        aws_secret_access_key=AWS_SECRET_KEY,
        endpoint_url=S3_ENDPOINT
    )

def extract_data():
    """EXTRACT: Consume la API de Rick and Morty"""
    print("--- Iniciando Extracción ---")
    url = "https://rickandmortyapi.com/api/character"
    all_characters = []
    
    # Paginación simple para traer los primeros 3 paginas (60 personajes)
    for page in range(1, 4):
        response = requests.get(f"{url}?page={page}")
        data = response.json()
        all_characters.extend(data['results'])
        print(f"Página {page} extraída.")
        
    return all_characters

def transform_data(data):
    """TRANSFORM: Limpieza y estructuración"""
    print("--- Iniciando Transformación ---")
    df = pd.DataFrame(data)
    
    # 1. Seleccionar columnas relevantes
    df = df[['id', 'name', 'status', 'species', 'gender', 'location', 'origin']]
    
    # 2. Extraer el nombre de objetos anidados (location y origin son dicts)
    df['location_name'] = df['location'].apply(lambda x: x['name'])
    df['origin_name'] = df['origin'].apply(lambda x: x['name'])
    
    # 3. Eliminar columnas viejas
    df = df.drop(columns=['location', 'origin'])
    
    # 4. Filtrar: Solo queremos personajes 'Humanos' (regla de negocio ficticia)
    df_humans = df[df['species'] == 'Human']
    
    print(f"Datos transformados. Total de Humanos encontrados: {len(df_humans)}")
    return df_humans

def load_data(df):
    """LOAD: Guardar en MinIO como Parquet"""
    print("--- Iniciando Carga ---")
    s3 = get_s3_client()
    
    # Crear bucket si no existe
    try:
        s3.create_bucket(Bucket=BUCKET_NAME)
        print(f"Bucket '{BUCKET_NAME}' asegurado.")
    except Exception as e:
        print(f"Nota sobre bucket: {e}")

    # Guardar dataframe como Parquet en memoria
    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False)
    
    # Subir a S3/MinIO
    file_name = "gold/humans_characters.parquet"
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=file_name,
        Body=buffer.getvalue()
    )
    print(f"Archivo guardado exitosamente en s3://{BUCKET_NAME}/{file_name}")

if __name__ == "__main__":
    # Esperar unos segundos para asegurar que MinIO esté listo (solo para este demo)
    import time
    time.sleep(5) 
    
    raw_data = extract_data()
    clean_df = transform_data(raw_data)
    load_data(clean_df)
    print("--- ETL Finalizado con Éxito ---")