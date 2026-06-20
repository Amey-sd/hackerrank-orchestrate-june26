import pandas as pd
from pathlib import Path
import importlib.util

BASE_DIR = Path(__file__).parent.parent.parent
main_py_path = BASE_DIR / "code" / "main.py"
spec = importlib.util.spec_from_file_location("processor", main_py_path)
processor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(processor)

def run_evaluation():
    sample_file = "sample_claims.csv"
    output_path = BASE_DIR / "code" / "evaluation" / "sample_output.csv"
    
    print("Running precision audit on sample_claims...")
    processor.run_analysis(sample_file, output_path)
    
    actual = pd.read_csv(BASE_DIR / "dataset" / sample_file)
    predicted = pd.read_csv(output_path)
    
    merged = pd.merge(actual, predicted, on='user_id', suffixes=('_act', '_pre'))
    
    # Calculate accuracy
    correct = (merged['claim_status_act'] == merged['claim_status_pre']).sum()
    accuracy = (correct / len(merged)) * 100
    
    print(f"\n--- PRECISION REPORT ---")
    print(f"Total Accuracy: {accuracy:.2f}%")
    
    # Breakdown by object
    for obj in merged['claim_object_act'].unique():
        subset = merged[merged['claim_object_act'] == obj]
        obj_acc = (subset['claim_status_act'] == subset['claim_status_pre']).mean() * 100
        print(f"Accuracy for {obj.upper()}: {obj_acc:.2f}%")

    # Log Failures for Debugging
    failures = merged[merged['claim_status_act'] != merged['claim_status_pre']]
    failures[['user_id', 'claim_object_act', 'claim_status_act', 'claim_status_pre']].to_csv(
        BASE_DIR / "code" / "evaluation" / "failure_audit.csv", index=False
    )
    print(f"Failures logged to code/evaluation/failure_audit.csv")

if __name__ == "__main__":
    run_evaluation()