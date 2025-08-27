import os
from azure.storage.blob import BlobServiceClient

AZURE_CONN_STR = os.getenv("AZURE_BLOB_CONN")
CONTAINER = os.getenv("AZURE_BLOB_CONTAINER", "historias")

def download_file(blob_name: str, download_path: str) -> str:
    """
    Descarga un archivo desde Azure Blob Storage y lo guarda localmente.
    """
    service = BlobServiceClient.from_connection_string(AZURE_CONN_STR)
    blob_client = service.get_blob_client(container=CONTAINER, blob=blob_name)

    with open(download_path, "wb") as file:
        data = blob_client.download_blob()
        file.write(data.readall())

    return download_path
