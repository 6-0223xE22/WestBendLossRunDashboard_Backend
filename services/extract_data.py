import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import logging
import re
from azure.storage.blob import BlobServiceClient
from pydantic import TypeAdapter
from model.pydantic_model import LossRunClaim
from langchain_openai import AzureChatOpenAI
from services.pdf_utils import extract_text_from_pdf
from services.sql_writer import insert_claims_data_to_azure
from typing import List
from utils.logger  import setup_logger
from dotenv import load_dotenv
try:
    load_dotenv()
except (PermissionError, OSError):
    pass

logger = setup_logger('extract_data')

def extract_data(blob_name):
    try:
        logger.info(f"Starting data extraction for blob: {blob_name}")

        # Initialize Blob Storage client
        connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        container_name = os.getenv("AZURE_STORAGE_CONTAINER_NAME")
        blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        container_client = blob_service_client.get_container_client(container_name)
        blob_client = container_client.get_blob_client(blob_name)

        # Download PDF and extract text
        pdf_bytes = blob_client.download_blob().readall()
        extracted_text = extract_text_from_pdf(pdf_bytes)
        logger.info("PDF text extraction completed.")

        # Load custom prompt from external file
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        prompt_path = os.path.join(base_dir, 'prompts', 'lossrun_prompt.txt')
        with open(prompt_path, 'r') as prompt_file:
            custom_prompt = prompt_file.read()

        full_prompt = custom_prompt.replace("{extracted_text}", extracted_text)

        # Initialize the Azure OpenAI LLM
        llm = AzureChatOpenAI(
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            api_version="2025-01-01-preview",
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            temperature=0
        )
        parsed_json = []
        response = llm.invoke(full_prompt)
        response = response.content
        try:
            # Models differ: some wrap the answer in a ```json fence, others return bare JSON.
            response = re.sub(r"```(?:json)?", "", response).strip()
            if response:
                parsed_json = json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"❌ Failed to parse JSON from LLM response: {str(e)}")
        
        if isinstance(parsed_json, dict):
                parsed_json = [parsed_json]
                
        structured_records = TypeAdapter(List[LossRunClaim]).validate_python(parsed_json)

        # Insert into SQL
        records = [r.model_dump(by_alias=True) for r in structured_records]
        print(records)
        insert_result = insert_claims_data_to_azure(records)
        if insert_result.get("status") == "success":
            logger.info(f"Data extraction and insertion completed successfully for blob: {blob_name}")
            return {"status": "success", "blob_name": blob_name}
        else:
            logger.error(f"Data insertion failed for blob: {blob_name}. Reason: {insert_result.get('message')}")
            return {"status": "error", "message": insert_result.get("message")}

    except Exception as e:
        logger.error(f"Error in extract_data for {blob_name}: {str(e)}")
        return {"status": "error", "message": str(e)}
