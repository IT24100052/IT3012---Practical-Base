from collections import deque
import heapq


# ============================================================
# SIMPLE REFLEX AGENT
# ============================================================

class SimpleReflexAgent:
    """
    Simple Reflex Agent.

    Uses only the current percept.
    It does not maintain internal memory.
    """

    def sense_and_act(self, percept):

        # IF food is here THEN move forward
        if percept["food_here"]:
            return "move_forward"

        # IF wall is ahead THEN turn left
        if percept["wall_ahead"]:
            return "turn_left"

        # ELSE move forward
        return "move_forward"


# ============================================================
# MODEL BASED AGENT
# ============================================================

class ModelBasedAgent:
    """
    Model-Based Agent.

    Maintains an internal memory of visited cells
    and previous actions.
    """

    LEFT_OF = {
        "Up": "Left",
        "Left": "Down",
        "Down": "Right",
        "Right": "Up"
    }

    def __init__(self):

        # Internal believed position
        self.believed_pos = (0, 0)

        # Cells already visited
        self.visited_cells = {(0, 0)}

        # Previous action
        self.last_action = None

        # Direction when previous action was taken
        self.last_facing = None

    def _cell_in_direction(self, direction):

        x, y = self.believed_pos

        if direction == "Up":
            y += 1

        elif direction == "Down":
            y -= 1

        elif direction == "Left":
            x -= 1

        elif direction == "Right":
            x += 1

        return (x, y)

    def sense_and_act(self, percept):

        # --------------------------------------------------------
        # Update internal state
        # --------------------------------------------------------

        if self.last_action == "move_forward":

            self.believed_pos = self._cell_in_direction(
                self.last_facing
            )

            self.visited_cells.add(
                self.believed_pos
            )

        # --------------------------------------------------------
        # Condition-action rules
        # --------------------------------------------------------

        if percept["food_here"]:

            action = "move_forward"

        elif percept["wall_ahead"]:

            left_direction = self.LEFT_OF[
                percept["facing"]
            ]

            left_cell = self._cell_in_direction(
                left_direction
            )

            if left_cell in self.visited_cells:

                action = "turn_right"

            else:

                action = "turn_left"

        else:

            action = "move_forward"

        # --------------------------------------------------------
        # Store action for next cycle
        # --------------------------------------------------------

        self.last_action = action
        self.last_facing = percept["facing"]

        return action


# ============================================================
# SEARCH AGENT - PRACTICAL 03
# ============================================================

class SearchAgent:
    """
    Goal-Based Search Agent.

    Implements:
        - Breadth-First Search (BFS)
        - Depth-First Search (DFS)
        - Uniform-Cost Search (UCS)

    The agent receives the global grid model from the percept
    and creates an offline plan to reach food.
    """

    def __init__(self):

        # Complete sequence of actions to execute
        self.plan = []

        # Select search algorithm
        # Change this to:
        # "BFS"
        # "DFS"
        # "UCS"
        self.active_algo = "BFS"

    # ========================================================
    # GET VALID NEIGHBOURS
    # ========================================================

    def get_neighbors(
        self,
        position,
        grid_size,
        walls
    ):
        """
        Returns all valid neighbouring states.

        Each result is:

            (new_position, action)

        Example:

            ((1, 2), "Right")
        """

        x, y = position

        width, height = grid_size

        possible_moves = [

            # Move Up
            (
                (x, y + 1),
                "Up"
            ),

            # Move Down
            (
                (x, y - 1),
                "Down"
            ),

            # Move Left
            (
                (x - 1, y),
                "Left"
            ),

            # Move Right
            (
                (x + 1, y),
                "Right"
            )
        ]

        neighbors = []

        for next_position, action in possible_moves:

            nx, ny = next_position

            # ------------------------------------------------
            # Check grid boundaries
            # ------------------------------------------------

            if nx < 0 or nx >= width:
                continue

            if ny < 0 or ny >= height:
                continue

            # ------------------------------------------------
            # Check walls
            # ------------------------------------------------

            if next_position in walls:
                continue

            # ------------------------------------------------
            # Valid neighbour
            # ------------------------------------------------

            neighbors.append(
                (
                    next_position,
                    action
                )
            )

        return neighbors

    # ========================================================
    # BFS
    # ========================================================

    def bfs_search(
        self,
        start,
        goal,
        grid_size,
        walls
    ):
        """
        Breadth-First Search.

        Uses a FIFO queue.

        BFS explores the shallowest states first.
        With equal movement costs, BFS returns a
        shortest path.
        """

        # FIFO frontier
        frontier = deque()

        # Start state with empty action path
        frontier.append(
            (
                start,
                []
            )
        )

        # Graph-search reached set
        reached = {start}

        while frontier:

            # Remove first item
            current, path = frontier.popleft()

            # ------------------------------------------------
            # Goal test
            # ------------------------------------------------

            if current == goal:

                return path

            # ------------------------------------------------
            # Expand current state
            # ------------------------------------------------

            for next_position, action in self.get_neighbors(
                current,
                grid_size,
                walls
            ):

                if next_position not in reached:

                    reached.add(
                        next_position
                    )

                    new_path = path + [
                        action
                    ]

                    frontier.append(
                        (
                            next_position,
                            new_path
                        )
                    )

        # No path found
        return []

    # ========================================================
    # DFS
    # ========================================================

    def dfs_search(
        self,
        start,
        goal,
        grid_size,
        walls
    ):
        """
        Depth-First Search.

        Uses a LIFO stack.

        DFS explores the deepest available state first.
        """

        # LIFO frontier
        frontier = []

        # Start state with empty path
        frontier.append(
            (
                start,
                []
            )
        )

        # Graph-search reached set
        reached = {start}

        while frontier:

            # Remove last item
            current, path = frontier.pop()

            # ------------------------------------------------
            # Goal test
            # ------------------------------------------------

            if current == goal:

                return path

            # ------------------------------------------------
            # Expand current state
            # ------------------------------------------------

            for next_position, action in self.get_neighbors(
                current,
                grid_size,
                walls
            ):

                if next_position not in reached:

                    reached.add(
                        next_position
                    )

                    new_path = path + [
                        action
                    ]

                    frontier.append(
                        (
                            next_position,
                            new_path
                        )
                    )

        # No path found
        return []

    # ========================================================
    # UCS
    # ========================================================

    def ucs_search(
        self,
        start,
        goal,
        grid_size,
        walls
    ):
        """
        Uniform-Cost Search.

        Uses a priority queue ordered by path cost g(n).

        Every movement in this environment costs 1.
        """

        # Priority queue
        frontier = []

        # Initial state:
        # cost = 0
        # position = start
        # path = []
        heapq.heappush(
            frontier,
            (
                0,
                start,
                []
            )
        )

        # Best cost found for each state
        reached = {}

        while frontier:

            # Remove lowest-cost state
            cost, current, path = heapq.heappop(
                frontier
            )

            # ------------------------------------------------
            # Ignore if a cheaper route already exists
            # ------------------------------------------------

            if (
                current in reached
                and reached[current] <= cost
            ):
                continue

            reached[current] = cost

            # ------------------------------------------------
            # Goal test
            # ------------------------------------------------

            if current == goal:

                return path

            # ------------------------------------------------
            # Expand current state
            # ------------------------------------------------

            for next_position, action in self.get_neighbors(
                current,
                grid_size,
                walls
            ):

                new_cost = cost + 1

                new_path = path + [
                    action
                ]

                heapq.heappush(
                    frontier,
                    (
                        new_cost,
                        next_position,
                        new_path
                    )
                )

        # No path found
        return []

    # ========================================================
    # MANHATTAN DISTANCE
    # ========================================================

    def manhattan_distance(
        self,
        a,
        b
    ):
        """
        Calculates Manhattan distance between two cells.

        Used to select the closest food.
        """

        return (
            abs(a[0] - b[0])
            +
            abs(a[1] - b[1])
        )

    # ========================================================
    # SENSE AND ACT
    # ========================================================

    def sense_and_act(
        self,
        percept
    ):
        """
        Creates a search plan when no plan currently exists.

        Then executes one action from that plan.
        """

        # ----------------------------------------------------
        # Create a new plan if necessary
        # ----------------------------------------------------

        if not self.plan:

            # Current agent position
            start = tuple(
                percept["agent_pos"]
            )

            # All remaining food
            all_food = percept["all_food"]

            # ------------------------------------------------
            # No food remaining
            # ------------------------------------------------

            if not all_food:

                return None

            # ------------------------------------------------
            # Find closest food
            # ------------------------------------------------

            goal = min(
                all_food,
                key=lambda food:
                    self.manhattan_distance(
                        start,
                        tuple(food)
                    )
            )

            # Grid dimensions
            grid_size = percept["grid_size"]

            # Convert walls to a set of tuples
            walls = {
                tuple(wall)
                for wall in percept["walls"]
            }

            # ------------------------------------------------
            # Select search algorithm
            # ------------------------------------------------

            if self.active_algo == "BFS":

                self.plan = self.bfs_search(
                    start,
                    goal,
                    grid_size,
                    walls
                )

            elif self.active_algo == "DFS":

                self.plan = self.dfs_search(
                    start,
                    goal,
                    grid_size,
                    walls
                )

            elif self.active_algo == "UCS":

                self.plan = self.ucs_search(
                    start,
                    goal,
                    grid_size,
                    walls
                )

            else:

                raise ValueError(
                    "Unknown search algorithm: "
                    + str(self.active_algo)
                )

        # ----------------------------------------------------
        # Execute next action
        # ----------------------------------------------------

        if self.plan:

            return self.plan.pop(0)

        # ----------------------------------------------------
        # No path available
        # ----------------------------------------------------

        return None