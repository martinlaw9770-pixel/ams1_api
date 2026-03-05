#!/usr/bin/env python3
"""
Daily database backup to a shared network drive as CSV files.
Reads configuration from environment variables or .env file.
"""

import os
import shutil
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# -------------------- Configuration --------------------
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is required")

# Target backup folder on the network drive (use raw string or forward slashes)
BACKUP_ROOT = os.getenv("BACKUP_PATH", r"G:\Backups\Database")
BACKUP_ROOT = Path(BACKUP_ROOT).resolve()

# List of tables to backup (use SQLAlchemy table names)
TABLES = os.getenv("BACKUP_TABLES", "spec_master,batch_log,specdoc_log,agency_mapping,item_master").split(",")

# Optional: create a subfolder with today's date
USE_DATE_SUBFOLDER = os.getenv("USE_DATE_SUBFOLDER", "true").lower() in ("true", "1", "yes")

# Optional: compress all CSVs into a single zip file
CREATE_ZIP = os.getenv("CREATE_ZIP", "false").lower() in ("true", "1", "yes")

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("backup.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# -------------------- Database export --------------------
def export_tables_to_csv(engine, tables, output_dir):
    """Export each table to a CSV file in output_dir. Returns list of file paths."""
    files = []
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    for table in tables:
        table = table.strip()
        if not table:
            continue
        if table not in existing_tables:
            logger.warning(f"Table '{table}' not found in database, skipping.")
            continue
        logger.info(f"Exporting table '{table}'...")
        df = pd.read_sql_table(table, engine)
        if df.empty:
            logger.info(f"Table '{table}' is empty, still creating CSV with headers.")
        file_path = Path(output_dir) / f"{table}.csv"
        df.to_csv(file_path, index=False)
        files.append(file_path)
    return files

# -------------------- File copy to network drive --------------------
def copy_files_to_destination(files, destination_dir):
    """Copy list of files to destination directory, creating subdir if needed."""
    destination_dir.mkdir(parents=True, exist_ok=True)
    for src in files:
        dst = destination_dir / src.name
        try:
            shutil.copy2(src, dst)  # copy2 preserves metadata
            logger.info(f"Copied {src.name} to {dst}")
        except Exception as e:
            logger.error(f"Failed to copy {src.name}: {e}")

def create_zip_file(files, zip_path):
    """Create a zip archive containing all files."""
    import zipfile
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in files:
            zipf.write(file, arcname=file.name)
    logger.info(f"Created zip archive: {zip_path}")
    return zip_path

# -------------------- Main --------------------
def main():
    logger.info("Starting database backup to network drive.")

    # Check if backup root is accessible
    if not BACKUP_ROOT.exists():
        logger.error(f"Backup root {BACKUP_ROOT} does not exist. Check network drive connectivity.")
        return

    # Create database engine
    try:
        engine = create_engine(DATABASE_URL, echo=False)
    except Exception as e:
        logger.error(f"Failed to create database engine: {e}")
        return

    # Determine target directory (with optional date subfolder)
    if USE_DATE_SUBFOLDER:
        today_str = datetime.now().strftime("%Y-%m-%d")
        target_dir = BACKUP_ROOT / today_str
    else:
        target_dir = BACKUP_ROOT

    # Create a temporary directory for CSV files
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        logger.info(f"Working in temporary directory: {tmpdir}")

        # Export tables to CSV
        csv_files = export_tables_to_csv(engine, TABLES, tmpdir)
        if not csv_files:
            logger.warning("No tables exported. Exiting.")
            return

        if CREATE_ZIP:
            # Create a zip file with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_name = f"backup_{timestamp}.zip"
            zip_path = Path(tmpdir) / zip_name
            create_zip_file(csv_files, zip_path)
            files_to_copy = [zip_path]
        else:
            files_to_copy = csv_files

        # Copy files to network drive
        copy_files_to_destination(files_to_copy, target_dir)

    logger.info("Backup process completed.")

if __name__ == "__main__":
    main()