
# A high-performance Python utility designed to fetch paginated log data from a REST API asynchronously and export the results into a Parquet file.

## 🚀 Features

- **Asynchronous Execution**: Uses `asyncio` and `httpx` for non-blocking I/O operations.
- **Concurrency Control**: Implements a `Semaphore` to limit the number of simultaneous requests (default: 20), preventing server-side exhaustion.
- **Rate Limit Handling**: Automatically detects `429 Too Many Requests` status codes and implements a 3-minute cool-down period.
- **Efficient Data Processing**: Utilizes `Polars` for fast data manipulation and memory-efficient Parquet storage.
- **Robust Logging**: Captures errors in an `app.log` file for troubleshooting without interrupting the script flow.

## 📋 Prerequisites

Ensure you have Python 3.8+ installed.
Libraries defined in `requirements.txt` file.
