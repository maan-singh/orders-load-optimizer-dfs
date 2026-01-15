from dataclasses import dataclass

@dataclass
class Order:
    id: str
    payout_cents: int
    weight_lbs: int
    volume_cuft: int
    is_hazmat: bool
    origin: str
    destination: str
    pickup_date: str
    delivery_date: str

@dataclass
class Truck:
    id: str
    max_weight_lbs: int
    max_volume_cuft: int
    origin: str
    destination: str

memo = {}

def optimize(truck: Truck, orders: list[Order]) -> dict:
    """
    Returns the optimal selection of orders and aggregate metrics.
    """
    memo.clear()

    valid_orders = []
    for order in orders:
        if order.origin != truck.origin:
            continue
        if order.destination != truck.destination:
            continue
        # ISO dates → lexicographic compare is safe
        if order.pickup_date > order.delivery_date:
            continue
        valid_orders.append(order)

    orders = valid_orders

    if not orders:
        return {
            "selected_order_ids": [],
            "total_payout_cents": 0,
            "total_weight_lbs": 0,
            "total_volume_cuft": 0,
            "utilization_weight_percent": 0.0,
            "utilization_volume_percent": 0.0,
        }
    # Optional but recommended: higher payout first → better pruning
    orders.sort(key=lambda o: o.payout_cents, reverse=True)
    # NEW: compute optimal payout (fills memo)
    best_payout(
        index=0,
        weight_left=truck.max_weight_lbs,
        volume_left=truck.max_volume_cuft,
        hazmat_used=False,
        orders=orders
    )

    # NEW: reconstruct chosen ones
    selected_order_ids = reconstruction(truck, orders)
    selected_orders = [
        order for order in orders if order.id in selected_order_ids
    ]
    total_payout_cents = sum(o.payout_cents for o in selected_orders)
    total_weight_lbs = sum(o.weight_lbs for o in selected_orders)
    total_volume_cuft = sum(o.volume_cuft for o in selected_orders)
    utilization_weight_percent = (
        (total_weight_lbs / truck.max_weight_lbs) * 100
        if truck.max_weight_lbs > 0 else 0.0
    )

    utilization_volume_percent = (
        (total_volume_cuft / truck.max_volume_cuft) * 100
        if truck.max_volume_cuft > 0 else 0.0
    )

    return {
        "truck_id": truck.id,
        "selected_order_ids": selected_order_ids,
        "total_payout_cents": total_payout_cents,
        "total_weight_lbs": total_weight_lbs,
        "total_volume_cuft": total_volume_cuft,
        "utilization_weight_percent": utilization_weight_percent,
        "utilization_volume_percent": utilization_volume_percent,
    }
    

def best_payout(index: int,
        weight_left: int,
        volume_left: int,
        hazmat_used: bool, 
        orders) -> int:
    """
    Returns the maximum payout achievable from this state onward.
    """
    if index == len(orders):
        return 0
    
    key = (index, weight_left, volume_left, hazmat_used)
    if key in memo:
        return memo[key]

    skip_payout = best_payout(
        index + 1,
        weight_left,
        volume_left,
        hazmat_used,
        orders
    )

    take_payout = 0
    order = orders[index]
    
    if order.weight_lbs <= weight_left and order.volume_cuft <= volume_left:
        if not hazmat_used or order.is_hazmat:
            take_payout = order.payout_cents + best_payout(
                index + 1,
                weight_left - order.weight_lbs,
                volume_left - order.volume_cuft,
                hazmat_used or order.is_hazmat,
                orders
            )
     
    memo[key] = max(skip_payout, take_payout)
    return memo[key]



def reconstruction(truck, orders):
    index = 0
    weight_left = truck.max_weight_lbs
    volume_left = truck.max_volume_cuft
    hazmat_used = False
    selected_orders = []

    while index < len(orders):
        best = best_payout(
            index,
            weight_left,
            volume_left,
            hazmat_used,
            orders
        )

        skip_payout = best_payout(
            index + 1,
            weight_left,
            volume_left,
            hazmat_used,
            orders
        )

        take_payout = 0
        order = orders[index]

        if order.weight_lbs <= weight_left and order.volume_cuft <= volume_left:
            if not hazmat_used or order.is_hazmat:
                take_payout = order.payout_cents + best_payout(
                    index + 1,
                    weight_left - order.weight_lbs,
                    volume_left - order.volume_cuft,
                    hazmat_used or order.is_hazmat,
                    orders
                )

        if take_payout >= skip_payout and take_payout == best:
            selected_orders.append(order.id)
            weight_left -= order.weight_lbs
            volume_left -= order.volume_cuft
            hazmat_used = hazmat_used or order.is_hazmat

        index += 1

    return selected_orders