from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn
import json
import os
import subprocess
import tempfile
from typing import List, Dict, Any

# Define the structure for a single prediction item
class PredictionItem(BaseModel):
    instance_id: str
    model_patch: str
    model_name_or_path: str

# Define the structure for the incoming request body
class EvaluationRequest(BaseModel):
    run_id: str = Field(..., description="A unique identifier for the run.")
    model_name: str = Field(default="api-model", description="The name of the model being evaluated.")
    k: int = Field(default=1, description="The 'k' in opt@k, number of predictions per instance.")
    timeout: int = Field(default=3600, description="Timeout in seconds for each evaluation task.")
    max_workers: int = Field(default=1, description="Number of parallel workers for evaluation.")
    predictions: List[PredictionItem] = Field(..., description="A list of prediction objects, like lines in a JSONL file.")

app = FastAPI()

@app.post("/evaluate", response_model=Dict[str, Any])
async def evaluate_predictions(request: EvaluationRequest):
    """
    Accepts a JSON object with evaluation parameters and model predictions,
    runs the GSO evaluation harness, and returns the final report.
    """
    # Create a temporary directory to store the predictions JSONL file
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create a temporary file path
        temp_predictions_path = os.path.join(temp_dir, "predictions.jsonl")

        # Write the predictions from the request into the temporary file
        with open(temp_predictions_path, "w") as f:
            for item in request.predictions:
                f.write(json.dumps(item.dict()) + "\n")

        # Define the command to run the evaluation script
        command = [
            "uv", "run", "src/gso/harness/opt_at_k.py",
            "--run_id", request.run_id,
            "--model_name", request.model_name,
            "--prediction_paths", temp_predictions_path,
            "--k", str(request.k),
            "--timeout", str(request.timeout),
            "--max_workers", str(request.max_workers),
        ]

        try:
            # Run the evaluation script from the project root
            process = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True,
                cwd="/app" # Use the WORKDIR defined in the Dockerfile
            )

            # Parse the stdout to find the path of the final report
            output_lines = process.stdout.strip().split('\n')
            report_path_line = [line for line in output_lines if "Results saved to" in line]
            
            if not report_path_line:
                raise HTTPException(
                    status_code=500,
                    detail={
                        "message": "Could not find report path in evaluation script output.",
                        "process.stdout": process.stdout,
                        "process.stderr": process.stderr,
                    }
                )

            report_path = report_path_line[-1].split("Results saved to ")[-1].strip()

            # Check if the report file exists and read it
            if os.path.exists(report_path):
                with open(report_path, 'r') as f:
                    report_data = json.load(f)
                return JSONResponse(status_code=200, content=report_data)
            else:
                raise HTTPException(
                    status_code=404,
                    detail={
                        "message": "Evaluation report file not found at the expected path.",
                        "path": report_path,
                        "process.stdout": process.stdout if process else None,
                        "process.stderr": process.stderr if process else None,
                    }
                )

        except subprocess.CalledProcessError as e:
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Evaluation script failed to execute.",
                    "e.stdout": e.stdout,
                    "e.stderr": e.stderr,
                    "process.stdout": process.stdout if process else None,
                    "process.stderr": process.stderr if process else None,
                }
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
