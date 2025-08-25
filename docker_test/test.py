import requests
import json
import os

def run_api_test():
    """
    Tests the GSO evaluation API running in a Docker container.
    """
    # 1. Define the path to the source predictions file
    # Using a relative path from the project root
    predictions_file_path = "src/gso/harness/input/deepseek-chat_maxiter_50_N_v0.51.1-no-hint-run_1/output.gso.jsonl"

    if not os.path.exists(predictions_file_path):
        print(f"Error: Predictions file not found at '{predictions_file_path}'")
        print("Please ensure you are running this script from the root of the 'gso' project directory.")
        return

    # 2. Read the JSONL file and parse it into a list of dictionaries
    predictions_list = []
    with open(predictions_file_path, 'r') as f:
        for line in f:
            # Ensure the line is not empty before parsing
            if line.strip():
                predictions_list.append(json.loads(line))

    # 3. Construct the request payload using the specified parameters
    payload = {
        "run_id": "deepseek-chat_maxiter_50_N_v0.51.1-no-hint-run_1",
        "model_name": "deepseek-chat",
        "k": 1,
        "timeout": 3600,  # Using default from main.py
        "max_workers": 1, # Using default from main.py
        "predictions": predictions_list
    }

    # 4. Define the API endpoint
    api_url = "http://localhost:8000/evaluate"

    print(f"Sending request to {api_url}...")
    print("Payload summary:")
    print(f"  run_id: {payload['run_id']}")
    print(f"  model_name: {payload['model_name']}")
    print(f"  k: {payload['k']}")
    print(f"  Number of predictions: {len(payload['predictions'])}")

    try:
        # 5. Send the POST request
        response = requests.post(api_url, json=payload, timeout=7200000) # Set a long timeout

        # 6. Process the response
        if response.status_code == 200:
            print("\n✅ Test successful! API returned a 200 OK response.")
            report_data = response.json()
            
            # Save the report to a file for inspection
            output_report_path = "docker_test/api_test_report.json"
            with open(output_report_path, 'w') as f:
                json.dump(report_data, f, indent=2)
            
            print(f"\n📄 Evaluation report received and saved to '{output_report_path}'")
            print("\nSummary from the report:")
            print(json.dumps(report_data.get("summary", {}), indent=2))

        else:
            print(f"\n❌ Test failed. API returned status code: {response.status_code}")
            print("Response content:")
            try:
                # Try to pretty-print if it's JSON, otherwise print as text
                print(json.dumps(response.json(), indent=2))
            except json.JSONDecodeError:
                print(response.text)

    except requests.exceptions.RequestException as e:
        print(f"\n❌ An error occurred while sending the request: {e}")
        print("Please ensure the Docker container 'gso-api-container' is running and port 8000 is correctly mapped.")

if __name__ == "__main__":
    run_api_test()