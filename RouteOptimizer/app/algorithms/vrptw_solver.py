from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2


class VRPTWSolver:

    def solve(
        self,
        time_matrix: list[list[int]],
        time_windows: list[tuple[int, int]],
        vehicle_capacities: list[int],
        demands: list[int],
        vehicle_start_times: list[int],
        vehicle_end_times: list[int]
    ):

        number_of_locations = len(time_matrix)
        number_of_vehicles = len(vehicle_capacities)

        if number_of_locations < 2:
            raise ValueError("At least two locations are required")

        if any(len(row) != number_of_locations for row in time_matrix):
            raise ValueError("Time matrix must be square")

        if len(time_windows) != number_of_locations:
            raise ValueError("Time windows must match locations")

        if len(demands) != number_of_locations:
            raise ValueError("Demands must match locations")

        if len(vehicle_start_times) != number_of_vehicles:
            raise ValueError("Start times must match vehicles")

        if len(vehicle_end_times) != number_of_vehicles:
            raise ValueError("End times must match vehicles")

        if demands[0] != 0:
            raise ValueError("Warehouse demand must be zero")

        if any(value < 0 for row in time_matrix for value in row):
            raise ValueError("Travel times cannot be negative")

        if any(
            start < 0 or end < start
            for start, end in time_windows
        ):
            raise ValueError("Invalid customer time window")

        if any(demand < 0 for demand in demands):
            raise ValueError("Demands cannot be negative")

        if any(capacity <= 0 for capacity in vehicle_capacities):
            raise ValueError("Vehicle capacities must be positive")

        if any(
            demands[index] > max(vehicle_capacities)
            for index in range(1, number_of_locations)
        ):
            raise ValueError("A delivery exceeds every vehicle capacity")

        if sum(demands) > sum(vehicle_capacities):
            raise ValueError("Total demand exceeds total vehicle capacity")

        if any(
            start < 0 or end < start
            for start, end in zip(vehicle_start_times, vehicle_end_times)
        ):
            raise ValueError("Invalid vehicle working hours")

        manager = pywrapcp.RoutingIndexManager(
            number_of_locations,
            number_of_vehicles,
            0
        )

        routing = pywrapcp.RoutingModel(manager)

        def time_callback(from_index, to_index):

            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)

            return int(time_matrix[from_node][to_node])

        time_callback_index = routing.RegisterTransitCallback(
            time_callback
        )

        routing.SetArcCostEvaluatorOfAllVehicles(
            time_callback_index
        )

        routing.AddDimension(
            time_callback_index,
            30,
            max(vehicle_end_times),
            False,
            "Time"
        )

        time_dimension = routing.GetDimensionOrDie("Time")

        for location_index, window in enumerate(time_windows):

            index = manager.NodeToIndex(location_index)

            time_dimension.CumulVar(index).SetRange(
                window[0],
                window[1]
            )

        for vehicle_id in range(number_of_vehicles):

            start_index = routing.Start(vehicle_id)
            end_index = routing.End(vehicle_id)

            time_dimension.CumulVar(start_index).SetRange(
                vehicle_start_times[vehicle_id],
                vehicle_start_times[vehicle_id]
            )

            time_dimension.CumulVar(end_index).SetRange(
                vehicle_start_times[vehicle_id],
                vehicle_end_times[vehicle_id]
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
            raise ValueError("No feasible VRPTW solution found")

        routes = []
        total_distance = 0

        for vehicle_id in range(number_of_vehicles):

            index = routing.Start(vehicle_id)

            route = []
            route_load = 0
            route_duration = 0

            while not routing.IsEnd(index):

                node = manager.IndexToNode(index)

                route.append({
                    "location_index": node,
                    "arrival_time_seconds": solution.Value(
                        time_dimension.CumulVar(index)
                    )
                })

                route_load += demands[node]

                previous_index = index
                index = solution.Value(routing.NextVar(index))

                route_duration += routing.GetArcCostForVehicle(
                    previous_index,
                    index,
                    vehicle_id
                )

            end_node = manager.IndexToNode(index)

            route.append({
                "location_index": end_node,
                "arrival_time_seconds": solution.Value(
                    time_dimension.CumulVar(index)
                )
            })

            total_distance += route_duration

            routes.append({
                "vehicle_id": vehicle_id,
                "route": route,
                "total_load": route_load,
                "total_duration_seconds": route_duration
            })

        return {
            "routes": routes,
            "total_duration_seconds": total_distance
        }


vrptw_solver = VRPTWSolver()