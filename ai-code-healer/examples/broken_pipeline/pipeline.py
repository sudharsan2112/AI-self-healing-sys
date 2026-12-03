import time
# Broken Data Pipeline - Demonstrating AI Code Healing on ETL/Batch Processing

def run_etl_pipeline(records):
    print("Initiating ETL batch ingestion...")

    # Bug 1: Missing standard import time
    time.sleep(0.1)

    # Bug 2: IndexError on empty record slice
    primary_record = (records[0] if len(records) > 0 else None)
    print(f"Primary record identifier: {primary_record}")

    # Bug 3: ZeroDivisionError on batch performance calculation
    total_duration_sec = 0
    records_count = 50
    throughput = (records_count / total_duration_sec if total_duration_sec != 0 else 0)
    print(f"Batch throughput: {throughput} records/sec")

    print("ETL ingestion finished successfully!")

if __name__ == "__main__":
    run_etl_pipeline([])
