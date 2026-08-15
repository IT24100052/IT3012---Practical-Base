# agent.py

from collections import deque
import heapq


class SearchAgent:
    """
    Goal-Based / Planning Agent.

    Implements:
    - Breadth-First Search (BFS)
    - Depth-First Search (DFS)
    - Uniform-Cost Search (UCS)
    """

    def __init__(self, algorithm="BFS"):
        self.plan = []
        self.active_algo = algorithm.upper()

        if self.active_algo not in ["BFS", "DFS", "UCS"]:
            raise ValueError(
                "Algorithm must be BFS, DFS, or UCS."
            )

    def _get_directions(self):
        """
        Return possible actions and their coordinate changes.
        """

        return [
            ("Up", 0, 1),
            ("Right", 1, 0),
            ("Down", 0, -1),
            ("Left", -1, 0)
        ]

    def _is_valid_state(self, state, walls, grid_size):
        """
        Check whether a state is inside the grid
        and is not a wall.
        """

        x, y = state
        width, height = grid_size

        return (
            0 <= x < width
            and 0 <= y < height
            and state not in walls
        )

    def bfs_search(self, start, goal, walls, grid_size):
        """
        Breadth-First Search.

        Uses:
        - FIFO queue
        - reached set

        BFS finds the shortest path when all actions
        have equal cost.
        """

        frontier = deque()
        frontier.append((start, []))

        reached = {start}

        while frontier:

            current, path = frontier.popleft()

            if current == goal:
                return path

            for action, dx, dy in self._get_directions():

                next_state = (
                    current[0] + dx,
                    current[1] + dy
                )

                if self._is_valid_state(
                    next_state,
                    walls,
                    grid_size
                ):

                    if next_state not in reached:

                        reached.add(next_state)

                        frontier.append(
                            (
                                next_state,
                                path + [action]
                            )
                        )

        return []

    def dfs_search(self, start, goal, walls, grid_size):
        """
        Depth-First Search.

        Uses:
        - LIFO stack
        - reached set
        """

        frontier = [
            (start, [])
        ]

        reached = {start}

        while frontier:

            current, path = frontier.pop()

            if current == goal:
                return path

            for action, dx, dy in self._get_directions():

                next_state = (
                    current[0] + dx,
                    current[1] + dy
                )

                if self._is_valid_state(
                    next_state,
                    walls,
                    grid_size
                ):

                    if next_state not in reached:

                        reached.add(next_state)

                        frontier.append(
                            (
                                next_state,
                                path + [action]
                            )
                        )

        return []

    def ucs_search(self, start, goal, walls, grid_size):
        """
        Uniform-Cost Search.

        Uses a priority queue ordered by
        total path cost g(n).

        Every movement has cost 1 in this grid.
        """

        frontier = []

        counter = 0

        heapq.heappush(
            frontier,
            (
                0,
                counter,
                start,
                []
            )
        )

        reached = {
            start: 0
        }

        while frontier:

            cost, _, current, path = heapq.heappop(
                frontier
            )

            if cost > reached.get(
                current,
                float("inf")
            ):
                continue

            if current == goal:
                return path

            for action, dx, dy in self._get_directions():

                next_state = (
                    current[0] + dx,
                    current[1] + dy
                )

                if self._is_valid_state(
                    next_state,
                    walls,
                    grid_size
                ):

                    new_cost = cost + 1

                    old_cost = reached.get(
                        next_state,
                        float("inf")
                    )

                    if new_cost < old_cost:

                        reached[next_state] = new_cost

                        counter += 1

                        heapq.heappush(
                            frontier,
                            (
                                new_cost,
                                counter,
                                next_state,
                                path + [action]
                            )
                        )

        return []

    def _manhattan_distance(self, position_a, position_b):
        """
        Calculate Manhattan distance between two grid cells.
        """

        return (
            abs(position_a[0] - position_b[0])
            + abs(position_a[1] - position_b[1])
        )

    def _find_closest_food(self, current_position, food):
        """
        Find the food pellet with the smallest
        Manhattan distance from the agent.
        """

        return min(
            food,
            key=lambda item: self._manhattan_distance(
                current_position,
                item
            )
        )

    def sense_and_act(self, percept: dict) -> str:
        """
        Create a complete search plan when the current
        plan is empty, then execute one action at a time.
        """

        current_position = tuple(
            percept["position"]
        )

        all_food = [
            tuple(food)
            for food in percept["all_food"]
        ]

        walls = {
            tuple(wall)
            for wall in percept["walls"]
        }

        grid_size = percept["grid_size"]

        # No food remains.
        if not all_food:
            return "Up"

        # Build a new plan only when the previous plan is empty.
        if not self.plan:

            target = self._find_closest_food(
                current_position,
                all_food
            )

            if self.active_algo == "BFS":

                self.plan = self.bfs_search(
                    current_position,
                    target,
                    walls,
                    grid_size
                )

            elif self.active_algo == "DFS":

                self.plan = self.dfs_search(
                    current_position,
                    target,
                    walls,
                    grid_size
                )

            elif self.active_algo == "UCS":

                self.plan = self.ucs_search(
                    current_position,
                    target,
                    walls,
                    grid_size
                )

        # Execute the next planned action.
        if self.plan:
            return self.plan.pop(0)

        # Fallback if no path exists.
        return self._safe_fallback(
            current_position,
            walls,
            grid_size
        )

    def _safe_fallback(self, position, walls, grid_size):
        """
        Return a valid movement if the search cannot
        find a path to food.
        """

        x, y = position

        for action, dx, dy in self._get_directions():

            next_state = (
                x + dx,
                y + dy
            )

            if self._is_valid_state(
                next_state,
                walls,
                grid_size
            ):
                return action

        return "Up"