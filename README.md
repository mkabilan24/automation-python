# automation-python
This repository demonstrates automation using Python, where repetitive and rule-based tasks are handled programmatically to improve efficiency, accuracy, and consistency. 

## LoggingDev
**AppLogger - Centralized Application Logging**
A robust Python logging utility that provides centralized log management with export capabilities and filtering options.

**Features**
    **Dual Output**: Logs to both file and console simultaneously
    **Export Formats**: Convert logs to CSV and XLSX formats for analysis
    **:Function Decorator**:: Automatically log function calls and exceptions with @app_logger.log_function_call
    **:Log Cleanup**::
        clear_logs_older_than(days) - Remove logs older than specified days
        clear_all_logs() - Completely clear all log files and exports
    **:Automatic Export Updates**:: Regenerate CSV/XLSX exports when logs are cleaned
