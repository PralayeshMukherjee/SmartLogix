from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2


class PDPSolver:

    def solve(
        self,
        distance_matrix: list[list[float]],
        demands: list[int],
        pickup_delivery_pairs: list[tuple[int, int]],
        vehicle_capacities: list[int]
    ):

        number_of_locations = len(distance_matrix)
        number_of_vehicles = len(vehicle_capacities)

        if number_of_locations < 2:
            raise ValueError("At least two locations are required")

        if any(len(row) != number_of_locations for row in distance_matrix):
            raise ValueError("Distance matrix must be square")

        if len(demands) != number_of_locations:
            raise ValueError("Demands must match locations")

        if not vehicle_capacities:
            raise ValueError("At least one vehicle is required")

        if demands[0] != 0:
            raise ValueError("Warehouse demand must be zero")

        if any(capacity <= 0 for capacity in vehicle_capacities):
            raise ValueError("Invalid vehicle capacity")

        if any(
            distance is None or distance < 0
            for row in distance_matrix
            for distance in row
        ):
            raise ValueError("Invalid distance matrix")

        if any(
            pickup == delivery
            or pickup <= 0
            or delivery <= 0
            or pickup >= number_of_locations
            or delivery >= number_of_locations
            for pickup, delivery in pickup_delivery_pairs
        ):
            raise ValueError("Invalid pickup-delivery pair")

        paired_locations = [
            location
            for pair in pickup_delivery_pairs
            for location in pair
        ]

        if len(paired_locations) != len(set(paired_locations)):
            raise ValueError("A location cannot belong to multiple pairs")

        if set(paired_locations) != set(range(1, number_of_locations)):
            raise ValueError("Every non-warehouse location must belong to a pair")

        if any(demands[pickup] <= 0 for pickup, _ in pickup_delivery_pairs):
            raise ValueError("Pickup demand must be positive")

        if any(demands[delivery] >= 0 for _, delivery in pickup_delivery_pairs):
            raise ValueError("Delivery demand must be negative")

        if any(
            demands[pickup] + demands[delivery] != 0
            for pickup, delivery in pickup_delivery_pairs
        ):
            raise ValueError("Pickup and delivery quantities must match")

        if any(capacity <= 0 for capacity in vehicle_capacities):
            raise ValueError("Vehicle capacities must be positive")

        manager = pywrapcp.RoutingIndexManager(
            number_of_locations,
            number_of_vehicles,
            0
        )

        routing = pywrapcp.RoutingModel(manager)

        def distance_callback(from_index, to_index):

            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)

            return int(round(distance_matrix[from_node][to_node]))

        distance_callback_index = routing.RegisterTransitCallback(
            distance_callback
        )

        routing.SetArcCostEvaluatorOfAllVehicles(
            distance_callback_index
        )

        def demand_callback(from_index):

            node = manager.IndexToNode(from_index)

            return demands[node]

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

        for pickup, delivery in pickup_delivery_pairs:

            pickup_index = manager.NodeToIndex(pickup)
            delivery_index = manager.NodeToIndex(delivery)

            routing.AddPickupAndDelivery(
                pickup_index,
                delivery_index
            )

            routing.solver().Add(
                routing.VehicleVar(pickup_index)
                == routing.VehicleVar(delivery_index)
            )

            routing.solver().Add(
                routing.CumulVar(pickup_index, "Capacity")
                <= routing.CumulVar(delivery_index, "Capacity")
            )

        search_parameters = (
            pywrapcp.DefaultRoutingSearchParameters()
        )

        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
        )

        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )

        search_parameters.time_limit.seconds = 10

        solution = routing.SolveWithParameters(search_parameters)

        if solution is None:
            raise ValueError("Unable to find a feasible pickup-delivery solution")

        routes = []
        total_distance = 0

        for vehicle_id in range(number_of_vehicles):

            index = routing.Start(vehicle_id)

            route = []
            route_load = 0
            route_distance = 0

            while not routing.IsEnd(index):

                node = manager.IndexToNode(index)

                route.append({
                    "location_index": node,
                    "load_before_visit": solution.Value(
                        routing.GetDimensionOrDie("Capacity").CumulVar(index)
                    )
                })

                route_load += demands[node]

                previous_index = index
                index = solution.Value(routing.NextVar(index))

                route_distance += routing.GetArcCostForVehicle(
                    previous_index,
                    index,
                    vehicle_id
                )

            route.append({
                "location_index": manager.IndexToNode(index),
                "load_before_visit": solution.Value(
                    routing.GetDimensionOrDie("Capacity").CumulVar(index)
                )
            })

            routes.append({
                "vehicle_id": vehicle_id,
                "route": route,
                "final_load": route_load,
                "total_distance_meters": route_distance,
                "total_distance_km": round(route_distance / 1000, 2)
            })

            total_distance += route_distance

        return {
            "routes": routes,
            "total_distance_meters": total_distance,
            "total_distance_km": round(total_distance / 1000, 2)
        }


pdp_solver = PDPSolver()