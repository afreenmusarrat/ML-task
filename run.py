import argparse
import yaml
import json
import logging
import time
import sys
import os
import pandas as pd
import numpy as np

def setup_logger(log_file):
    #Set up Python logging to write to the specified file
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger()

def write_metrics(output_path, metrics_data):
    #Write the metrics to a JSON file and print to stdout
    with open(output_path, 'w') as f:
        json.dump(metrics_data, f, indent=4) 
    print(json.dumps(metrics_data, indent=4))

def main():
    start_time = time.time()
    
    # Parse Command Line Arguments
    parser = argparse.ArgumentParser(description="MLOps Batch Job")
    parser.add_argument('--input', required=True, help="Path to input CSV")
    parser.add_argument('--config', required=True, help="Path to config YAML")
    parser.add_argument('--output', required=True, help="Path to output JSON")
    parser.add_argument('--log-file', required=True, dest='log_file', help="Path to log file")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)
    logger.info("Job start timestamp") 

    version = "unknown" # Default fallback for error reporting
    
    try:
        # Load + Validate Config 
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file {args.config} missing")
            
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
            
        # Validate required fields 
        required_keys = ['seed', 'window', 'version']
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Invalid config structure: missing '{key}'")

        version = config['version']
        seed = config['seed']
        window = config['window']
        
        # Set deterministic seed 
        np.random.seed(seed)
        logger.info(f"Config loaded + validated (seed={seed}, window={window}, version={version})") 

        # Load + Validate Dataset 
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Missing input file: {args.input}") 
            
        try:
            df = pd.read_csv(args.input)
        except Exception as e:
            raise ValueError(f"Invalid CSV format: {str(e)}") 
            
        if df.empty:
            raise ValueError("Empty file provided") 
            
        if 'close' not in df.columns:
            raise ValueError("Missing required column (close)") 

        rows_loaded = len(df)
        logger.info(f"Rows loaded: {rows_loaded}")

        # Processing: Rolling Mean & Signal
        logger.info("Processing steps: computing rolling mean and generating signals")
        
        # Compute rolling mean on 'close'
        df['rolling_mean'] = df['close'].rolling(window=window).mean()
        
        # Generate signal: 1 if close > rolling_mean, else 0
        # Fill NaNs with 0
        df['signal'] = np.where(df['close'] > df['rolling_mean'], 1, 0)

        # Metrics + Timing
        signal_rate = df['signal'].mean()
        latency_ms = int((time.time() - start_time) * 1000)
        
        logger.info(f"Metrics summary: rows_processed={rows_loaded}, signal_rate={signal_rate:.4f}")

        success_metrics = {
            "version": version,
            "rows_processed": rows_loaded,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }
        
        write_metrics(args.output, success_metrics)
        logger.info("Job end + status: success")
        sys.exit(0)

    except Exception as e:
        logger.error(f"Validation error / Exception: {str(e)}")
        
        error_metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        
        write_metrics(args.output, error_metrics) # Metrics file written in error cases
        logger.info("Job end + status: error")
        sys.exit(1) # Exit code: non-zero failure

if __name__ == "__main__":
    main()