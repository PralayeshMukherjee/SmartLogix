
from ortools.constraint_solver import pywrapcp, routing_enums_pb2


def solve_dynamic_cvrp(
    distance_matrix,
    demands,
    vehicle_capacities,
    vehicle_start_indices,
    depot_index
):
    num_nodes = len(distance_matrix)
    num_vehicles = len(vehicle_capacities)

    if num_vehicles == 0:
        raise ValueError("At least one available vehicle is required")

    if num_nodes == 0:
        raise ValueError("Distance matrix cannot be empty")

    if any(len(row) != num_nodes for row in distance_matrix):
        raise ValueError("Distance matrix must be square")

    if len(demands) != num_nodes:
        raise ValueError("Demands must match the number of nodes")

    if len(vehicle_start_indices) != num_vehicles:
        raise ValueError("Each vehicle must have a starting location")

    if not 0 <= depot_index < num_nodes:
        raise ValueError("Invalid depot index")

    if any(index < 0 or index >= num_nodes for index in vehicle_start_indices):
        raise ValueError("Invalid vehicle starting index")

    if any(capacity < 0 for capacity in vehicle_capacities):
        raise ValueError("Vehicle capacities cannot be negative")

    if any(demand < 0 for demand in demands):
        raise ValueError("Demands cannot be negative")

    if demands[depot_index] != 0:
        raise ValueError("Depot demand must be zero")

    for index in vehicle_start_indices:
        if demands[index] != 0:
            raise ValueError("Vehicle starting locations must have zero demand")

    if sum(demands) > sum(vehicle_capacities):
        raise ValueError("Total delivery demand exceeds available capacity")

    starts = vehicle_start_indices
    ends = [depot_index] * num_vehicles

    manager = pywrapcp.RoutingIndexManager(
        num_nodes,
        num_vehicles,
        starts,
        ends
    )

    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)

        return int(distance_matrix[from_node][to_node])

    distance_callback_index = routing.RegisterTransitCallback(
        distance_callback
    )

    routing.SetArcCostEvaluatorOfAllVehicles(
        distance_callback_index
    )

    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(
        demand_callback
    )

    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,
        vehicle_capacities,
        True,
        "Capacity"
    )

    search_parameters = pywrapcp.DefaultRoutingSearchParameters()

    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )

    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )

    search_parameters.time_limit.FromSeconds(10)

    solution = routing.SolveWithParameters(search_parameters)

    if solution is None:
        raise ValueError("No feasible dynamic route found")

    routes = []

    for vehicle_index in range(num_vehicles):
        index = routing.Start(vehicle_index)

        route_indices = []
        total_distance = 0
        total_demand = 0

        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route_indices.append(node)

            next_index = solution.Value(routing.NextVar(index))
            next_node = manager.IndexToNode(next_index)

            total_distance += distance_matrix[node][next_node]
            total_demand += demands[node]

            index = next_index

        route_indices.append(manager.IndexToNode(index))

        routes.append({
            "vehicle_index": vehicle_index,
            "route_indices": route_indices,
            "total_distance_meters": total_distance,
            "total_demand": total_demand
        })

    return routes