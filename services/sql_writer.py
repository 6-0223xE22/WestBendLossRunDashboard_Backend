import os
import pymssql
from dateutil import parser
from dotenv import load_dotenv
from utils.logger import setup_logger

try:
    load_dotenv()
except (PermissionError, OSError):
    pass
logger = setup_logger('sql_writer')

def parse_date_safe(value):
    try:
        return parser.parse(value).date() if value else None
    except Exception:
        return None

def insert_claims_data_to_azure(data_list):
    try:
        conn = pymssql.connect(
            server=os.getenv('DB_SERVER'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME'),
            port=int(os.getenv('DB_PORT', 1433))
        )
        cursor = conn.cursor()
        logger.info("✅ Database connection established.")

        insert_query = """
            INSERT INTO ClaimsData (
                PolicyNumber, PolicyPeriod, PolicyType, PolicyTerm, AccountName, Carriers,
                ClaimNumber, ClaimDate, LossType,  LossDescription, LossLocation,
                ClaimTypeAnalysis, LossPaid, ExpensePaid, MedicalPaid, TotalPaid,
                TotalReserve, Recovery, TotalIncurred, HighestIncurred, TotalIncurredPerYear,
                TotalClaims, LossYear, LossPeriod, AccidentDate, ResolutionTime, PolicyEffective
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for idx, record in enumerate(data_list):
            try:
                values = (
                    record.get('Policy Number'),
                    record.get('Policy Period'),
                    record.get('Policy Type'),
                    record.get('Policy Term'),
                    record.get('Account Name'),
                    record.get('Carriers'),
                    record.get('Claim Number'),
                    parse_date_safe(record.get('Claim Date')),
                    record.get('Loss Type'),
                    record.get('Description of Loss'),
                    record.get('LocationOfLoss'),
                    record.get('Claim Type Analysis'),
                    record.get('Loss Paid'),
                    record.get('Expense Paid'),
                    record.get('Medical Paid'),
                    record.get('Total Paid'),
                    record.get('Total Reserve'),
                    record.get('Recovery'),
                    record.get('Total Incurred'),
                    record.get('Highest Incurred'),
                    record.get('Total Incurred per Year'),
                    record.get('Total Claims'),
                    record.get('Loss Year'),
                    record.get('Loss Period'),
                    parse_date_safe(record.get('AccidentDate')),
                    record.get('Resolution Time'),
                    parse_date_safe(record.get('Policy Effective'))
                )
                cursor.execute(insert_query, values)
            except Exception as e:
                logger.error(f"❌ Insert failed at index {idx}: {e}")
                logger.error(f"Record data: {record}")

        conn.commit()
        logger.info("✅ All records inserted successfully into Azure SQL Database.")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"❌ General Error inserting data into Azure SQL: {e}")
        return {"status": "error", "message": str(e)}

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()
            logger.info("✅ Database connection closed.")