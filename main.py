from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

from server import optimize, Order, Truck

app = FastAPI()


# ----------- Request Models -----------

class OrderIn(BaseModel):
    id: str
    payout_cents: int
    weight_lbs: int
    volume_cuft: int
    is_hazmat: bool
    origin: str
    destination: str
    pickup_date: str
    delivery_date: str


class TruckIn(BaseModel):
    id: str
    max_weight_lbs: int
    max_volume_cuft: int
    origin: str
    destination: str


class OptimizeRequest(BaseModel):
    truck: TruckIn
    orders: List[OrderIn]


# ----------- API Endpoints -----------

@app.post("/api/v1/load-optimizer/optimize")
def optimize_endpoint(req: OptimizeRequest):
    try:
        # Basic validation
        if req.truck.max_weight_lbs <= 0 or req.truck.max_volume_cuft <= 0:
            raise ValueError("Truck capacities must be positive")
        if len(req.orders) > 25:
          raise HTTPException(
              status_code=413,
              detail="Too many orders in request (max 25)"
          )
        
        truck = Truck(**req.truck.dict())
        orders = [Order(**o.dict()) for o in req.orders]

        return optimize(truck, orders)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/healthz")
def health_check():
    return {"status": "ok"}
