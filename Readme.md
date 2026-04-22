# MLOps Batch Job Task
# Author: Musarrat Afreen

## Local Run Instructions
1. Install dependencies: `pip install -r requirements.txt`
2. Run the script:
   ```bash
   python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
   ```
   
## Docker commands:
```bash
docker build -t mlops-task
docker run --rm mlops-task  
``` 

## Example metrics output:

## Success Output(json):
{
"version": "v1",
"rows_processed": 10000,
"metric": "signal_rate",
"value": 0.4990,
"latency_ms": 127,
"seed": 42,
"status": "success"
}


## Error Output(json):
{
"version": "v1",
"status": "error",
"error_message": "Missing required column (close)"
}
