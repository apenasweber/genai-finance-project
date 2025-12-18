from pathlib import Path
from loguru import logger
from docling.document_converter import DocumentConverter
import hashlib
from config.config import AppConfig

def read_file(file_path: Path) -> str:
    """
    Read a single file and return the contents.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    try:
        converter = DocumentConverter()
        result = converter.convert(str(file_path))
        markdown_content = result.document.export_to_markdown()
        logger.info(f"Successfully processed {file_path}")
        return markdown_content
    except Exception as e:
        logger.error(f"Failed to process {file_path}: {e}")
        raise

def extract_metadata(filename: str) -> dict:
    """
    Extract metadata from a filename.
    """

    file_parts = filename.split(" ")
    return {
        "company_name": file_parts[-1],
        "quarter": file_parts[-2],
        "year": file_parts[-3],
        "original_file_path": filename
    }

def process_files(cfg: AppConfig) -> dict:

    cfg.result_folder.mkdir(parents=True, exist_ok=True)
    pdf_files = list(cfg.files_folder.glob("*.pdf"))
    md_files = list(cfg.result_folder.glob("*.md"))

    output_files = {}

    for file in pdf_files:
        if file.stem not in [md.stem for md in md_files]:
            ## read the file
            content = read_file(file)
            ## write the result
            (cfg.result_folder / f"{file.stem}.md").write_text(content)

        metadata = extract_metadata(str(file.stem))
        ## generate a unique id for the file
        file_id = hashlib.sha256(str(file).encode()).hexdigest()
        ## add the file to the output files
        output_files[file_id] = {
            "original_file_path": file,
            "processed_file_path": cfg.result_folder / f"{file.stem}.md",
            "metadata": metadata
        }
    
    return output_files