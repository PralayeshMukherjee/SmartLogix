from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2


class TSPSolver:

    def solve(self, distance_matrix: list[list[float]]):

        number_of_locations = len(distance_matrix)

        if number_of_locations < 2:
            raise ValueError("At least two locations are required")

        if any(len(row) != number_of_locations for row in distance_matrix):
            raise ValueError("Distance matrix must be square")

        if any(
            distance is None or distance < 0
            for row in distance_matrix
            for distance in row
        ):
            raise ValueError("Distance matrix contains invalid values")

        manager = pywrapcp.RoutingIndexManager(
            number_of_locations,
            1,
            0
        )

        routing = pywrapcp.RoutingModel(manager)

        def distance_callback(from_index, to_index):

            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)

            return int(distance_matrix[from_node][to_node])

        transit_callback_index = routing.RegisterTransitCallback(
            distance_callback
        )

        routing.SetArcCostEvaluatorOfAllVehicles(
            transit_callback_index
        )

        search_parameters = (
            pywrapcp.DefaultRoutingSearchParameters()
        )

        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )

        search_parameters.time_limit.seconds = 5

        solution = routing.SolveWithParameters(search_parameters)

        if solution is None:
            raise ValueError("Unable to find an optimized route")

        index = routing.Start(0)

        route = []
        total_distance = 0

        while not routing.IsEnd(index):

            node = manager.IndexToNode(index)
            route.append(node)

            previous_index = index
            index = solution.Value(routing.NextVar(index))

            total_distance += routing.GetArcCostForVehicle(
                previous_index,
                index,
                0
            )

        route.append(manager.IndexToNode(index))

        return {
            "route": route,
            "total_distance_meters": total_distance,
            "total_distance_km": round(total_distance / 1000, 2)
        }


tsp_solver = TSPSolver()