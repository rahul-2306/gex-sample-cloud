import logging
import os
import sqlite3
import tempfile

from google.cloud import storage

logger = logging.getLogger(__name__)


def _client():
    return storage.Client()


def download_database(local_path):
    """
    Restore the SQLite database from Cloud Storage if present.
    """

    bucket_name = os.getenv("DB_BUCKET")
    object_name = os.getenv("DB_OBJECT", "sample.db")

    if not bucket_name:
        logger.info("DB_BUCKET not configured. Skipping restore.")
        return

    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    bucket = _client().bucket(bucket_name)
    blob = bucket.blob(object_name)

    if not blob.exists():
        logger.info("No database found in Cloud Storage.")
        return

    blob.download_to_filename(local_path)

    logger.info("Database restored from Cloud Storage.")


def upload_database(local_path):
    """
    Create a consistent SQLite backup and upload it to Cloud Storage.
    """

    bucket_name = os.getenv("DB_BUCKET")
    object_name = os.getenv("DB_OBJECT", "sample.db")

    logger.info("upload_database() called")

    if not bucket_name:
        logger.info("DB_BUCKET not configured. Skipping upload.")
        return

    if not os.path.exists(local_path):
        logger.warning("Database file does not exist: %s", local_path)
        return

    fd, snapshot = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    try:
        logger.info("Creating SQLite backup...")

        src = sqlite3.connect(local_path)
        dst = sqlite3.connect(snapshot)

        src.backup(dst)

        dst.close()
        src.close()

        logger.info("Uploading snapshot to Cloud Storage...")

        bucket = _client().bucket(bucket_name)
        blob = bucket.blob(object_name)

        blob.upload_from_filename(snapshot)

        logger.info("Snapshot uploaded successfully.")

    except Exception:
        logger.exception("Failed to upload SQLite snapshot.")
        raise

    finally:
        if os.path.exists(snapshot):
            os.remove(snapshot)
