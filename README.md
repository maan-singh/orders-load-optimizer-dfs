# SmartLoad Optimization API

## Overview

This service selects the optimal subset of shipping orders for a truck
to maximize payout while respecting weight, volume, hazmat, route,
and time-window constraints.

## Tech Stack

- Python 3.11
- FastAPI
- In-memory dynamic programming
- Docker

## How to run

```bash
git clone <your-repo-url>
cd <repo-folder>
docker compose up --build
```
