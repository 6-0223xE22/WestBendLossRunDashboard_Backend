import io
import pdfplumber
from utils.logger import setup_logger
import logging
logger = setup_logger('pdf_utils')


def extract_text_from_pdf(pdf_bytes):
    """Extracts text from a PDF file stored as bytes."""
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:  # Convert bytes to a file-like object
            extracted_texts = [page.extract_text() for page in pdf.pages if page.extract_text()]
            logger.info("Data extracted from PDF successfully.")
        
        if not extracted_texts:
            logger.info("No extractable text found in the PDF.")
            return "No extractable text found in the PDF."  # Handle empty PDFs
        
        return "\n".join(extracted_texts)
    except Exception as e:
            logger.error(f"❌ Error extracting text from PDF: {str(e)}")
            return "Error extracting text from PDF."
