# Quantitative Trading API: Telecom & 5G Sector

An end-to-end algorithmic trading pipeline that fetches live market data, engineers momentum-based features, and serves machine learning predictions via a REST API. 

This project specifically targets telecommunications and hardware infrastructure stocks (e.g., QCOM, NOK) to analyze high-conviction momentum shifts.

## System Architecture

```mermaid
graph LR
    A[Yahoo Finance Data] -->|data_pipeline.py| B[(SQLite Database)]
    B -->|ml_engine.py| C{Random Forest Model}
    C -->|Balanced Weights| D[Flask REST API]
    D -->|JSON Payload| E((Client / Terminal))
    style C fill:#f9f,stroke:#333,stroke-width:2px