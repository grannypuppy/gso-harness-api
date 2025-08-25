bash ./src/gso/harness/scripts/pull_images.sh

uvicorn harness_api.main:app --host 0.0.0.0 --port 8000 --reload