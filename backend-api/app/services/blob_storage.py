"""Azure Blob Storage service."""
import logging
from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
from azure.identity import DefaultAzureCredential
from datetime import datetime, timedelta
from typing import Optional

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class BlobStorageService:
    """Service for Azure Blob Storage operations."""
    
    def __init__(self):
        if settings.azure_storage_connection_string:
            self.client = BlobServiceClient.from_connection_string(
                settings.azure_storage_connection_string
            )
        else:
            # Use managed identity
            account_url = f"https://{settings.azure_storage_account_name}.blob.core.windows.net"
            self.client = BlobServiceClient(account_url, credential=DefaultAzureCredential())
        
        self.container_name = settings.azure_storage_container_name
    
    def get_blob_url(self, blob_name: str, expiry_hours: int = 24) -> str:
        """
        Get a SAS URL for accessing a blob.
        
        Args:
            blob_name: Name of the blob
            expiry_hours: Hours until SAS token expires
            
        Returns:
            Full blob URL with SAS token
        """
        try:
            blob_client = self.client.get_blob_client(
                container=self.container_name,
                blob=blob_name
            )
            
            # Generate SAS token
            sas_token = generate_blob_sas(
                account_name=settings.azure_storage_account_name,
                container_name=self.container_name,
                blob_name=blob_name,
                account_key=self._get_account_key(),
                permission=BlobSasPermissions(read=True),
                expiry=datetime.utcnow() + timedelta(hours=expiry_hours),
            )
            
            return f"{blob_client.url}?{sas_token}"
            
        except Exception as e:
            logger.error(f"Failed to generate blob URL: {e}")
            # Fallback to URL without SAS (will fail if container is private)
            return blob_client.url
    
    def _get_account_key(self) -> Optional[str]:
        """Extract account key from connection string."""
        if settings.azure_storage_connection_string:
            parts = dict(item.split('=', 1) for item in settings.azure_storage_connection_string.split(';') if '=' in item)
            return parts.get('AccountKey')
        return None
    
    async def upload_blob(self, blob_name: str, data: bytes, content_type: str = "image/jpeg") -> str:
        """
        Upload blob to storage.
        
        Args:
            blob_name: Name for the blob
            data: Blob data as bytes
            content_type: Content type
            
        Returns:
            Blob URL
        """
        try:
            blob_client = self.client.get_blob_client(
                container=self.container_name,
                blob=blob_name
            )
            
            blob_client.upload_blob(
                data,
                overwrite=True,
                content_settings={"content_type": content_type}
            )
            
            logger.info(f"Uploaded blob: {blob_name}")
            return blob_client.url
            
        except Exception as e:
            logger.error(f"Failed to upload blob: {e}")
            raise
    
    async def delete_blob(self, blob_name: str):
        """Delete blob from storage."""
        try:
            blob_client = self.client.get_blob_client(
                container=self.container_name,
                blob=blob_name
            )
            blob_client.delete_blob()
            logger.info(f"Deleted blob: {blob_name}")
        except Exception as e:
            logger.error(f"Failed to delete blob: {e}")
            raise


# Global instance
blob_service = BlobStorageService()
