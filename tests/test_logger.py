import logging
import os
import pytest
from src.daemonflow.logger import setup_logger

def test_setup_logger_creates_file_and_logs(tmp_path):
    # Set up a temporary log file path
    test_log_file = str(tmp_path / "test_run.log")
    
    # Initialize a unique logger for this test case
    logger = setup_logger(name="TestLogger", log_file=test_log_file, level=logging.INFO)
    
    # Emit a canary log message
    test_message = "Enforcing order on data pipeline entropy."
    logger.info(test_message)
    
    # Force the file handlers to flush and close so Windows releases the file handle
    for handler in list(logger.handlers):
        handler.flush()
        handler.close()
        logger.removeHandler(handler) # Remove it so subsequent test runs don't reuse it
    
    # Assertions
    assert os.path.exists(test_log_file), f"Log file was not created at: {test_log_file}"
    
    with open(test_log_file, "r", encoding="utf-8") as f:
        log_content = f.read()
        
    assert "INFO" in log_content
    assert "TestLogger" in log_content
    assert test_message in log_content