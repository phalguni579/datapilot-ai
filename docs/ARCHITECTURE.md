# DataPilot AI — Initial Architecture

```text
Browser (React + Vite)
        |
        | POST /api/datasets/upload
        v
Node / Express API (port 5000)
        |
        | multipart/form-data
        v
Python / FastAPI engine (port 8000)
        |
        +-- CSV / Excel reader
        +-- Dataset profiler
        +-- Safe basic cleaner
        +-- Numerical statistics
        +-- Isolation Forest anomaly detection
        |
        v
JSON response -> Express -> React
```

## Current scope

The current MVP handles one uploaded file per request and returns a JSON analysis response. The frontend displays the profile summary, statistics, anomaly count, and numerical columns available for later forecasting.

## Next engineering milestones

1. Validate file contents and improve error handling.
2. Add a dataset preview and interactive charts.
3. Implement explicit Ask Your Data operations on the dataframe.
4. Add persistence, authentication, and object storage.
5. Add forecasting only when a meaningful date/time column and target metric are identified.
6. Add an LLM explanation layer that receives computed results, not the raw workbook by default.
