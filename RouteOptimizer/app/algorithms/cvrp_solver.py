from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2


class CVRPSolver:

    def solve(
        self,
        distance_matrix: list[list[float]],
        demands: list[int],
        vehicle_capacities: list[int]
    ):

        number_of_locations = len(distance_matrix)
        number_of_vehicles = len(vehicle_capacities)

        if number_of_locations < 2:
            raise ValueError("At least two locations are required")

        if len(demands) != number_of_locations:
            raise ValueError("Demands must match the number of locations")

        if not vehicle_capacities:
            raise ValueError("At least one vehicle is required")

        if any(len(row) != number_of_locations for row in distance_matrix):
            raise ValueError("Distance matrix must be square")

        if any(
            distance is None or distance < 0
            for row in distance_matrix
            for distance in row
        ):
            raise ValueError("Distance matrix contains invalid values")

        if any(demand < 0 for demand in demands):
            raise ValueError("Demands cannot be negative")

        if demands[0] != 0:
            raise ValueError("Warehouse demand must be zero")

        if any(capacity <= 0 for capacity in vehicle_capacities):
            raise ValueError("Vehicle capacities must be positive")

        if any(
            demands[index] > max(vehicle_capacities)
            for index in range(1, number_of_locations)
        ):
            raise ValueError("A delivery exceeds every vehicle capacity")

        if sum(demands) > sum(vehicle_capacities):
            raise ValueError("Total demand exceeds total vehicle capacity")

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
            raise ValueError("Unable to find a feasible CVRP solution")

        routes = []
        total_distance = 0

        for vehicle_id in range(number_of_vehicles):

            index = routing.Start(vehicle_id)

            route = []
            route_distance = 0
            route_load = 0

            while not routing.IsEnd(index):

                node = manager.IndexToNode(index)
                route.append(node)

                route_load += demands[node]

                previous_index = index
                index = solution.Value(routing.NextVar(index))

                route_distance += routing.GetArcCostForVehicle(
                    previous_index,
                    index,
                    vehicle_id
                )

            route.append(manager.IndexToNode(index))

            routes.append({
                "vehicle_id": vehicle_id,
                "route_indices": route,
                "total_load": route_load,
                "total_distance_meters": route_distance,
                "total_distance_km": round(route_distance / 1000, 2)
            })

            total_distance += route_distance

        return {
            "routes": routes,
            "total_distance_meters": total_distance,
            "total_distance_km": round(total_distance / 1000, 2)
        }


cvrp_solver = CVRPSolver()