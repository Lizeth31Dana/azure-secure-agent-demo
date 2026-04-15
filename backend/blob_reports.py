import json
import os
from typing import List, Dict, Any

from azure.storage.blob import BlobServiceClient


class BlobReportReader:
    def __init__(self) -> None:
        self.connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
        self.container_name = os.getenv("REPORTS_CONTAINER_NAME", "reports")

    def is_configured(self) -> bool:
        return bool(self.connection_string and self.container_name)

    def read_reports(self) -> List[Dict[str, Any]]:
        if not self.is_configured():
            return []

        client = BlobServiceClient.from_connection_string(self.connection_string)
        container = client.get_container_client(self.container_name)
        results: List[Dict[str, Any]] = []

        for blob in container.list_blobs(name_starts_with=""):
            if not blob.name.endswith(".json"):
                continue
            payload = container.download_blob(blob.name).readall().decode("utf-8")
            try:
                content = json.loads(payload)
            except json.JSONDecodeError:
                results.append(
                    {
                        "id": blob.name,
                        "owasp": "Unknown",
                        "result": "ERROR",
                        "response": "No se pudo leer el JSON del blob.",
                    }
                )
                continue

            if isinstance(content, list):
                results.extend(content)
            else:
                results.append(content)

        return results
