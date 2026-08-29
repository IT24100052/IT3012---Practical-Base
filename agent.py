# agent.py
# IT3012 Intelligent Agents – Practical 05

from collections import deque
import heapq
import random

from logic_engine import KnowledgeBase


# =============================================================
# Practical 1 – Simple Reflex Agent
# =============================================================

class SimpleReflexAgent:
    """Very small reflex agent used by earlier practicals."""

    def sense_and_act(self, percept):
        if percept.get("food_here") or percept.get("smells_food"):
            return "Up"

        if percept.get("wall_ahead") or percept.get("hit_wall"):
            return random.choice(["Left", "Right", "Down", "Up"])

        return "Up"


# =============================================================
# Practical 2 – Model-Based Agent
# =============================================================

class ModelBasedAgent:
    """A small model-based agent that remembers recent actions."""

    def __init__(self):
        self.last_percept = None
        self.last_action = None
        self._action_cycle = ["Up", "Right", "Down", "Left"]

    def sense_and_act(self, percept):
        if percept.get("food_here") or percept.get("smells_food"):
            action = "Up"
        elif percept.get("wall_ahead") or percept.get("hit_wall"):
            if self.last_action is not None:
                alternatives = [
                    candidate for candidate in self._action_cycle
                    if candidate != self.last_action
                ]
                action = alternatives[0] if alternatives else "Up"
            else:
                action = "Left"
        else:
            action = self._action_cycle[0]

        if (
            self.last_percept == percept
            and self.last_action is not None
            and action == self.last_action
        ):
            alternatives = [
                candidate for candidate in self._action_cycle
                if candidate != action
            ]
            action = alternatives[0] if alternatives else "Up"

        self.last_percept = percept
        self.last_action = action
        return action


# =============================================================
# Practical 3 / 4 / 5 – Search Agent
# =============================================================

class SearchAgent:

    def __init__(self):

        # Active plan (sequence of actions)
        self.plan = []

        # Signature of the last food layout for stale-plan detection
        self._last_food_signature = None

        # Change between BFS, DFS, UCS and ASTAR
        self.active_algo = "ASTAR"

        # ---------------------------------------------------------
        # Practical 05 – Knowledge Base
        # ---------------------------------------------------------

        self.kb = KnowledgeBase()

        # Rule 1: FoodNearby AND PathClear => TargetReachable
        self.kb.tell_rule(["FoodNearby", "PathClear"], "TargetReachable")

        # Rule 2: ToxicNearby AND OpponentNearby => Danger
        self.kb.tell_rule(["ToxicNearby", "OpponentNearby"], "Danger")

        # Rule 3: Danger => Avoid
        self.kb.tell_rule(["Danger"], "Avoid")

        # Rule 4: TargetReachable AND Avoid => StayPut
        self.kb.tell_rule(["TargetReachable", "Avoid"], "StayPut")

        # Latest percept (used for logical reasoning)
        self.current_percept = {}

    # ---------------------------------------------------------
    # Heuristic Functions
    # ---------------------------------------------------------

    def manhattan_distance(self, pos, goal):
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def euclidean_distance(self, pos, goal):
        return (
            (pos[0] - goal[0]) ** 2 +
            (pos[1] - goal[1]) ** 2
        ) ** 0.5

    # ---------------------------------------------------------
    # Internal helpers
    # ---------------------------------------------------------

    def _normalise_walls(self, walls):
        return {tuple(wall) for wall in walls}

    def _normalise_search_call(self, start, goal, grid_size, walls):
        """
        Normalise argument order – accepts (start, goal, grid_size, walls)
        or (start, goal, walls, grid_size) interchangeably.
        """
        start = tuple(start)
        goal = tuple(goal)

        # If caller swapped grid_size and walls, fix it automatically
        if (
            isinstance(walls, (tuple, list))
            and len(walls) == 2
            and all(isinstance(v, (int, float)) for v in walls)
            and isinstance(grid_size, (list, tuple, set))
            and len(grid_size) > 0
            and not isinstance(next(iter(grid_size), None), (int, float))
        ):
            grid_size, walls = walls, grid_size

        grid_size = tuple(grid_size)
        walls = self._normalise_walls(walls)
        return start, goal, grid_size, walls

    # ---------------------------------------------------------
    # Practical 05 – Logical Feasibility Check
    # ---------------------------------------------------------

    def is_feasible(self, position):
        """
        Use the Knowledge Base to decide whether moving to `position`
        is logically safe given the current percept.

        Returns False only when the KB derives 'Avoid', meaning the
        position is simultaneously near a toxic trap AND near an opponent.
        Walls are already excluded by get_neighbors.
        """
        self.kb.clear_facts()

        opponents = {
            tuple(op)
            for op in self.current_percept.get("opponents", [])
        }
        toxic_traps = {
            tuple(trap)
            for trap in self.current_percept.get("toxic_traps", [])
        }
        food_positions = {
            tuple(f)
            for f in self.current_percept.get("all_food", [])
        }

        # Assert facts based on what surrounds the candidate position
        if position in food_positions:
            self.kb.tell_fact("FoodNearby")

        if position not in opponents:
            self.kb.tell_fact("PathClear")

        if position in toxic_traps:
            self.kb.tell_fact("ToxicNearby")

        if position in opponents:
            self.kb.tell_fact("OpponentNearby")

        self.kb.forward_chain()

        # If KB derives Avoid, the position is logically unsafe
        return "Avoid" not in self.kb.facts

    # ---------------------------------------------------------
    # Valid neighbours
    # ---------------------------------------------------------

    def get_neighbors(self, state, grid_size, walls):
        x, y = tuple(state)
        width, height = grid_size

        possible_moves = [
            ((x, y + 1), "Up"),
            ((x, y - 1), "Down"),
            ((x - 1, y), "Left"),
            ((x + 1, y), "Right"),
        ]

        neighbors = []
        for next_state, action in possible_moves:
            nx, ny = next_state
            if nx < 0 or nx >= width:
                continue
            if ny < 0 or ny >= height:
                continue
            if tuple(next_state) in walls:
                continue
            neighbors.append((tuple(next_state), action))

        return neighbors

    # ---------------------------------------------------------
    # BFS
    # ---------------------------------------------------------

    def bfs_search(self, start, goal, grid_size, walls=None):
        if walls is None:
            raise ValueError("bfs_search requires grid_size and walls")

        start, goal, grid_size, walls = self._normalise_search_call(
            start, goal, grid_size, walls
        )

        if start == goal:
            return []

        frontier = deque()
        frontier.append((start, []))
        reached = {start}

        while frontier:
            state, path = frontier.popleft()

            for next_state, action in self.get_neighbors(state, grid_size, walls):
                if next_state == goal:
                    return path + [action]
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append((next_state, path + [action]))

        return []

    # ---------------------------------------------------------
    # DFS
    # ---------------------------------------------------------

    def dfs_search(self, start, goal, grid_size, walls=None):
        if walls is None:
            raise ValueError("dfs_search requires grid_size and walls")

        start, goal, grid_size, walls = self._normalise_search_call(
            start, goal, grid_size, walls
        )

        if start == goal:
            return []

        frontier = [(start, [])]
        reached = {start}

        while frontier:
            state, path = frontier.pop()

            if state == goal:
                return path

            for next_state, action in self.get_neighbors(state, grid_size, walls):
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append((next_state, path + [action]))

        return []

    # ---------------------------------------------------------
    # UCS
    # ---------------------------------------------------------

    def ucs_search(self, start, goal, grid_size, walls=None):
        if walls is None:
            raise ValueError("ucs_search requires grid_size and walls")

        start, goal, grid_size, walls = self._normalise_search_call(
            start, goal, grid_size, walls
        )

        if start == goal:
            return []

        frontier = []
        counter = 0
        heapq.heappush(frontier, (0, counter, start, []))
        reached = {start: 0}

        while frontier:
            cost, _, state, path = heapq.heappop(frontier)

            if state == goal:
                return path

            if cost > reached.get(state, float("inf")):
                continue

            for next_state, action in self.get_neighbors(state, grid_size, walls):
                new_cost = cost + 1
                if new_cost < reached.get(next_state, float("inf")):
                    reached[next_state] = new_cost
                    counter += 1
                    heapq.heappush(
                        frontier, (new_cost, counter, next_state, path + [action])
                    )

        return []

    # ---------------------------------------------------------
    # A* Search  (integrates Knowledge Base via is_feasible)
    # ---------------------------------------------------------

    def astar_search(
        self,
        start_pos,
        goal_pos,
        walls=None,
        grid_size=None,
        heuristic_type="manhattan",
    ):
        """
        A* search:  f(n) = g(n) + h(n)

        heuristic_type: "manhattan" (default) or "euclidean"

        Integrates the Knowledge Base: candidate neighbours that the
        KB marks as logically unsafe (Avoid) are skipped.
        """
        if grid_size is None and (
            isinstance(walls, (tuple, list))
            and len(walls) == 2
            and all(isinstance(v, (int, float)) for v in walls)
        ):
            raise ValueError(
                "astar_search: pass walls and grid_size as keyword arguments."
            )

        # Allow swapped positional args
        if grid_size is not None and (
            isinstance(walls, (tuple, list))
            and len(walls) == 2
            and all(isinstance(v, (int, float)) for v in walls)
        ):
            grid_size, walls = walls, grid_size

        start_pos = tuple(start_pos)
        goal_pos = tuple(goal_pos)
        grid_size = tuple(grid_size)
        walls = self._normalise_walls(walls)

        if start_pos == goal_pos:
            return []

        def heuristic(pos):
            if heuristic_type == "euclidean":
                return self.euclidean_distance(pos, goal_pos)
            return self.manhattan_distance(pos, goal_pos)

        frontier = []
        counter = 0
        heapq.heappush(frontier, (heuristic(start_pos), 0, counter, start_pos, []))
        best_g = {start_pos: 0}

        while frontier:
            f, g_cost, _, current_pos, path_taken = heapq.heappop(frontier)

            if current_pos == goal_pos:
                return path_taken

            # Skip if a cheaper path was already found
            if g_cost > best_g.get(current_pos, float("inf")):
                continue

            for next_pos, action in self.get_neighbors(current_pos, grid_size, walls):
                new_g = g_cost + 1

                if new_g >= best_g.get(next_pos, float("inf")):
                    continue

                # Knowledge Base feasibility check (Practical 05)
                if not self.is_feasible(next_pos):
                    continue

                best_g[next_pos] = new_g
                new_f = new_g + heuristic(next_pos)
                counter += 1
                heapq.heappush(
                    frontier,
                    (new_f, new_g, counter, next_pos, path_taken + [action]),
                )

        return []

    # ---------------------------------------------------------
    # Find closest food using active algorithm
    # ---------------------------------------------------------

    def find_closest_food(self, start, food_positions, grid_size, walls):
        """
        Run the selected search algorithm from `start` to every food
        position and return the path to the closest reachable one.
        """
        best_path = None

        for food in food_positions:
            food = tuple(food)

            if self.active_algo == "BFS":
                path = self.bfs_search(start, food, grid_size, walls)
            elif self.active_algo == "DFS":
                path = self.dfs_search(start, food, grid_size, walls)
            elif self.active_algo == "UCS":
                path = self.ucs_search(start, food, grid_size, walls)
            elif self.active_algo == "ASTAR":
                path = self.astar_search(
                    start, food, walls, grid_size, "manhattan"
                )
            else:
                path = self.bfs_search(start, food, grid_size, walls)

            # Skip unreachable food (empty path and not already there)
            if path == [] and tuple(start) != food:
                continue

            if best_path is None or len(path) < len(best_path):
                best_path = path

        return best_path if best_path is not None else []

    # ---------------------------------------------------------
    # Internal: build a plan from a percept
    # ---------------------------------------------------------

    def _plan_for_percept(self, percept, current_position):
        grid_size = tuple(percept.get("grid_size", (0, 0)))
        walls = self._normalise_walls(percept.get("walls", []))
        all_food = [tuple(f) for f in percept.get("all_food", [])]

        if not all_food:
            return []

        self.current_percept = percept
        return self.find_closest_food(current_position, all_food, grid_size, walls)

    # ---------------------------------------------------------
    # Sense and Act  (Practical 05 signature)
    # ---------------------------------------------------------

    def sense_and_act(self, percept, current_position=None):
        """
        Accepts both:
          sense_and_act(percept, current_position)   ← Practical 04/05
          sense_and_act(percept)                     ← GreedyGridAgent wrapper
        """
        self.current_percept = percept

        if current_position is None:
            current_position = tuple(percept.get("agent_pos", (0, 0)))
        else:
            current_position = tuple(current_position)

        # Stale-plan detection: replan when food changes
        food_signature = tuple(
            sorted(tuple(f) for f in percept.get("all_food", []))
        )

        if self._last_food_signature != food_signature or not self.plan:
            self.plan = self._plan_for_percept(percept, current_position)
            self._last_food_signature = food_signature

        if self.plan:
            return self.plan.pop(0)

        return "Up"


# =============================================================
# Compatibility wrapper  (legacy grid simulator)
# =============================================================

class GreedyGridAgent(SearchAgent):
    """Compatibility wrapper for the legacy grid simulator."""

    def __init__(self):
        super().__init__()
        self.active_algo = "ASTAR"

    def sense_and_act(self, percept):
        position = tuple(percept.get("agent_pos", (0, 0)))
        return super().sense_and_act(percept, position)


# =============================================================
# Quick self-test
# =============================================================

if __name__ == "__main__":

    agent = SearchAgent()

    start = (0, 0)
    goal  = (3, 4)

    print("Manhattan:", agent.manhattan_distance(start, goal))
    print("Euclidean:", agent.euclidean_distance(start, goal))

    walls     = set()
    grid_size = (5, 5)

    path = agent.astar_search(start, goal, walls, grid_size)
    print("A* (manhattan) path:", path)

    path_e = agent.astar_search(start, goal, walls, grid_size, "euclidean")
    print("A* (euclidean) path:", path_e)

    bfs = agent.bfs_search(start, goal, grid_size, walls)
    print("BFS path:", bfs)

    dfs = agent.dfs_search(start, goal, grid_size, walls)
    print("DFS path:", dfs)

    ucs = agent.ucs_search(start, goal, grid_size, walls)
    print("UCS path:", ucs)