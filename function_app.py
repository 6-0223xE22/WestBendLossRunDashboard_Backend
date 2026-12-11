import azure.functions as func
import logging
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.extract_data import extract_data

app = func.FunctionApp()

@app.blob_trigger(arg_name="myblob", path="lossrundashboard/{name}",
                               connection="AzureWebJobsStorage") 
def blob_trigger(myblob: func.InputStream):
    try:
        logging.info(f"Python blob trigger function processed blob"
                    f"Name: {myblob.name}"
                    f"Blob Size: {myblob.length} bytes")
        blob_name = myblob.name  # e.g., "loss-run-pdf-container/Chubb_Federal.pdf"
        container_name = "lossrundashboard"
        # Clean up blob name by removing the container name prefix
        prefix = f"{container_name}/"
        if blob_name.startswith(prefix):
            blob_name = blob_name[len(prefix):]  # e.g., "Chubb_Federal.pdf"
        logging.info(f"Generating Reports for: {blob_name}")
        extraction_result = extract_data(blob_name)
        if extraction_result.get("status") == "success":
            logging.info(f"Report is generated. Extracted data stored in: {extraction_result.get('blob_name')}")
        else:
            logging.error(f"Extraction failed for {blob_name}. Reason: {extraction_result.get('message')}")
    except Exception as e:
        logging.exception(f"Unhandled error in blob trigger function for blob {myblob.name}: {str(e)}")

@app.route(route="health", auth_level=func.AuthLevel.ANONYMOUS)
def health(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse("ok")
