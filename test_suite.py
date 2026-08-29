import unittest
from agent import SimpleReflexAgent, ModelBasedAgent, SearchAgent
from logic_engine import KnowledgeBase


# =============================================================
# Practicals 1 & 2 – Reflex Agents
# =============================================================

class TestPractical1And2_ReflexAgents(unittest.TestCase):
    """
    Tests for Practicals 1 & 2: Simple Reflex and Model-Based Agents.
    Focuses on Condition-Action rules, partial observability, and memory.
    """

    def setUp(self):
        try:
            self.simple_agent = SimpleReflexAgent()
            self.model_agent  = ModelBasedAgent()
        except NameError:
            self.fail("Agent classes not found.")

    def test_simple_reflex_logic(self):
        """Test 1: Simple Reflex Agent should react purely to immediate percepts."""
        percept_food = {"wall_ahead": False, "food_here": True}
        action = self.simple_agent.sense_and_act(percept_food)
        self.assertIsNotNone(action, "SimpleReflexAgent returned None")

        percept_wall = {"wall_ahead": True, "food_here": False}
        action_wall = self.simple_agent.sense_and_act(percept_wall)
        self.assertIn(
            action_wall, ["Left", "Right", "Down", "Up"],
            "Agent did not output a valid movement action when facing a wall.",
        )

    def test_model_based_memory(self):
        """Test 2: Model-Based Agent should maintain internal state to escape loops."""
        percept = {"wall_ahead": True, "food_here": False}
        action_1 = self.model_agent.sense_and_act(percept)
        action_2 = self.model_agent.sense_and_act(percept)
        self.assertNotEqual(
            action_1,
            action_2,
            "ModelBasedAgent returned the same action twice – memory not working.",
        )


# =============================================================
# Practical 3 – BFS Search Agent
# =============================================================

class TestPractical3_SearchAgent(unittest.TestCase):
    """Tests for Practical 3: BFS problem-solving agent."""

    def setUp(self):
        try:
            self.search_agent = SearchAgent()
        except NameError:
            self.fail("SearchAgent class not found.")

    def test_bfs_shortest_path(self):
        """Test 3: BFS must find the optimal (shortest) path in a static maze."""
        grid_size = (4, 4)
        start_pos = (0, 0)
        goal_pos  = (3, 3)
        walls     = [(1, 0), (2, 0), (0, 2), (1, 2), (2, 2)]

        try:
            path = self.search_agent.bfs_search(start_pos, goal_pos, walls, grid_size)
        except AttributeError:
            self.fail("bfs_search not implemented in SearchAgent.")

        self.assertIsNotNone(path, "BFS returned None.")
        self.assertIsInstance(path, list, "BFS should return a list of action strings.")
        self.assertEqual(
            len(path), 6,
            f"BFS did not find the optimal path. Expected 6 steps, got {len(path)}.",
        )

    def test_bfs_unreachable_goal(self):
        """Test 4: BFS must return [] or None when goal is blocked."""
        grid_size = (3, 3)
        start_pos = (0, 0)
        goal_pos  = (2, 2)
        walls     = [(1, 2), (2, 1), (1, 1)]

        path = self.search_agent.bfs_search(start_pos, goal_pos, walls, grid_size)
        is_empty_or_none = (path is None) or (len(path) == 0)
        self.assertTrue(
            is_empty_or_none,
            "BFS should return None or [] when the goal is unreachable.",
        )


# =============================================================
# Practical 4 – DFS, UCS, A* Search
# =============================================================

class TestPractical4_AdvancedSearch(unittest.TestCase):
    """Tests for Practical 4: DFS, UCS, and A* search algorithms."""

    def setUp(self):
        self.agent     = SearchAgent()
        self.grid_size = (5, 5)
        self.start     = (0, 0)
        self.goal      = (4, 4)
        self.walls     = [(1, 0), (1, 1), (1, 2)]

    # --- DFS ---

    def test_dfs_finds_a_path(self):
        """Test 5: DFS should find some path (not necessarily optimal)."""
        path = self.agent.dfs_search(
            self.start, self.goal, self.grid_size, self.walls
        )
        self.assertIsNotNone(path, "DFS returned None.")
        self.assertIsInstance(path, list)
        self.assertGreater(len(path), 0, "DFS returned empty path for reachable goal.")

    def test_dfs_unreachable(self):
        """Test 6: DFS returns [] or None when goal is unreachable."""
        walls = [(1, 0), (0, 1)]   # wall off start
        path  = self.agent.dfs_search((0, 0), (2, 2), (3, 3), walls)
        self.assertTrue(
            path is None or len(path) == 0,
            "DFS should return [] or None for unreachable goal.",
        )

    # --- UCS ---

    def test_ucs_finds_optimal_path(self):
        """Test 7: UCS should find the shortest cost path (uniform costs)."""
        path_bfs = self.agent.bfs_search(
            self.start, self.goal, self.grid_size, self.walls
        )
        path_ucs = self.agent.ucs_search(
            self.start, self.goal, self.grid_size, self.walls
        )
        self.assertIsNotNone(path_ucs, "UCS returned None.")
        self.assertEqual(
            len(path_ucs),
            len(path_bfs),
            f"UCS path length ({len(path_ucs)}) should equal BFS ({len(path_bfs)}).",
        )

    def test_ucs_unreachable(self):
        """Test 8: UCS returns [] or None when goal is unreachable."""
        walls = [(1, 0), (0, 1)]
        path  = self.agent.ucs_search((0, 0), (2, 2), (3, 3), walls)
        self.assertTrue(path is None or len(path) == 0)

    # --- A* ---

    def test_astar_manhattan_path(self):
        """Test 9: A* with Manhattan heuristic finds the optimal path."""
        path_bfs   = self.agent.bfs_search(
            self.start, self.goal, self.grid_size, self.walls
        )
        path_astar = self.agent.astar_search(
            self.start, self.goal, self.walls, self.grid_size, "manhattan"
        )
        self.assertIsNotNone(path_astar, "A* (manhattan) returned None.")
        self.assertEqual(
            len(path_astar),
            len(path_bfs),
            "A* (manhattan) should match BFS path length.",
        )

    def test_astar_euclidean_path(self):
        """Test 10: A* with Euclidean heuristic also finds an optimal path."""
        path_bfs   = self.agent.bfs_search(
            self.start, self.goal, self.grid_size, self.walls
        )
        path_astar = self.agent.astar_search(
            self.start, self.goal, self.walls, self.grid_size, "euclidean"
        )
        self.assertIsNotNone(path_astar, "A* (euclidean) returned None.")
        self.assertEqual(
            len(path_astar),
            len(path_bfs),
            "A* (euclidean) should match BFS path length.",
        )

    def test_astar_unreachable(self):
        """Test 11: A* returns [] or None when goal is unreachable."""
        walls = [(1, 0), (0, 1)]
        path  = self.agent.astar_search(
            (0, 0), (2, 2), walls, (3, 3), "manhattan"
        )
        self.assertTrue(path is None or len(path) == 0)

    def test_heuristics_return_numbers(self):
        """Test 12: Heuristic functions return non-negative numbers."""
        pos  = (1, 2)
        goal = (4, 5)
        m = self.agent.manhattan_distance(pos, goal)
        e = self.agent.euclidean_distance(pos, goal)
        self.assertIsInstance(m, (int, float))
        self.assertIsInstance(e, (int, float))
        self.assertGreaterEqual(m, 0)
        self.assertGreaterEqual(e, 0)


# =============================================================
# Practical 5 – Knowledge Base + Logic Engine
# =============================================================

class TestPractical5_KnowledgeBase(unittest.TestCase):
    """Tests for Practical 05: KnowledgeBase and forward chaining."""

    def setUp(self):
        self.kb = KnowledgeBase()

    def test_tell_and_query_fact(self):
        """Test 13: tell_fact and query work correctly."""
        self.kb.tell_fact("Alpha")
        self.assertIn("Alpha", self.kb.facts)
        self.assertTrue(self.kb.query("Alpha"))
        self.assertFalse(self.kb.query("Beta"))

    def test_single_premise_rule(self):
        """Test 14: Single-premise rule A → B is derived correctly."""
        self.kb.tell_rule(["A"], "B")
        self.kb.tell_fact("A")
        self.kb.forward_chain()
        self.assertIn("B", self.kb.facts)

    def test_multi_premise_rule_both_present(self):
        """Test 15: A AND B → C is derived when both A and B are present."""
        self.kb.tell_rule(["A", "B"], "C")
        self.kb.tell_fact("A")
        self.kb.tell_fact("B")
        self.kb.forward_chain()
        self.assertIn("C", self.kb.facts)

    def test_multi_premise_rule_partial(self):
        """Test 16: A AND B → C is NOT derived when only A is present."""
        self.kb.tell_rule(["A", "B"], "C")
        self.kb.tell_fact("A")
        self.kb.forward_chain()
        self.assertNotIn("C", self.kb.facts)

    def test_chained_rules(self):
        """Test 17: A → B → C chain derives all facts."""
        self.kb.tell_rule(["A"], "B")
        self.kb.tell_rule(["B"], "C")
        self.kb.tell_fact("A")
        self.kb.forward_chain()
        self.assertIn("B", self.kb.facts)
        self.assertIn("C", self.kb.facts)

    def test_no_duplicate_facts(self):
        """Test 18: Adding the same fact twice does not create duplicates."""
        self.kb.tell_fact("X")
        self.kb.tell_fact("X")
        # facts is a set – length must be 1
        self.assertEqual(
            len([f for f in self.kb.facts if f == "X"]),
            1,
            "Duplicate fact found in KB",
        )

    def test_clear_facts_keeps_rules(self):
        """Test 19: clear_facts removes facts but preserves rules."""
        self.kb.tell_rule(["A"], "B")
        self.kb.tell_fact("A")
        self.kb.forward_chain()
        self.kb.clear_facts()
        self.assertEqual(len(self.kb.facts), 0)
        self.assertGreater(len(self.kb.rules), 0)

    def test_forward_chain_fixpoint(self):
        """Test 20: forward_chain runs until fixpoint (no new facts)."""
        self.kb.tell_rule(["A"], "B")
        self.kb.tell_rule(["B"], "C")
        self.kb.tell_rule(["C"], "D")
        self.kb.tell_fact("A")
        self.kb.forward_chain()
        for fact in ["B", "C", "D"]:
            self.assertIn(fact, self.kb.facts, f"Fixpoint failed: {fact} not derived")

    def test_grid_kb_safe_cell(self):
        """Test 21: Grid KB marks a food cell as TargetReachable (safe)."""
        self.kb.tell_rule(["FoodNearby", "PathClear"],       "TargetReachable")
        self.kb.tell_rule(["ToxicNearby", "OpponentNearby"], "Danger")
        self.kb.tell_rule(["Danger"],                        "Avoid")
        self.kb.tell_fact("FoodNearby")
        self.kb.tell_fact("PathClear")
        self.kb.forward_chain()
        self.assertIn("TargetReachable", self.kb.facts)
        self.assertNotIn("Avoid", self.kb.facts)

    def test_grid_kb_dangerous_cell(self):
        """Test 22: Grid KB marks toxic+opponent cell as Avoid."""
        self.kb.tell_rule(["FoodNearby", "PathClear"],       "TargetReachable")
        self.kb.tell_rule(["ToxicNearby", "OpponentNearby"], "Danger")
        self.kb.tell_rule(["Danger"],                        "Avoid")
        self.kb.tell_fact("ToxicNearby")
        self.kb.tell_fact("OpponentNearby")
        self.kb.forward_chain()
        self.assertIn("Danger", self.kb.facts)
        self.assertIn("Avoid",  self.kb.facts)


# =============================================================
# Practical 5 – Search + KB Integration
# =============================================================

class TestPractical5_SearchAndKBIntegration(unittest.TestCase):
    """Integration tests: SearchAgent uses KB to filter unsafe cells."""

    def setUp(self):
        self.agent = SearchAgent()
        self.agent.active_algo = "ASTAR"

    def test_is_feasible_safe_position(self):
        """Test 23: is_feasible returns True for an empty cell."""
        self.agent.current_percept = {
            "all_food":    [],
            "opponents":   [],
            "toxic_traps": [],
        }
        result = self.agent.is_feasible((3, 3))
        self.assertTrue(result, "is_feasible should return True for empty cell")

    def test_is_feasible_toxic_and_opponent(self):
        """Test 24: is_feasible returns False when cell has both toxic trap and opponent."""
        pos = (2, 2)
        self.agent.current_percept = {
            "all_food":    [],
            "opponents":   [list(pos)],
            "toxic_traps": [pos],
        }
        result = self.agent.is_feasible(pos)
        self.assertFalse(result, "is_feasible should return False for toxic+opponent cell")

    def test_sense_and_act_returns_valid_action(self):
        """Test 25: sense_and_act returns a valid direction string."""
        percept = {
            "grid_size":  (5, 5),
            "agent_pos":  [0, 0],
            "walls":      [],
            "all_food":   [(4, 4)],
            "toxic_traps": [],
            "opponents":  [],
            "score":      0,
            "remaining_food": 1,
            "collision":  False,
        }
        action = self.agent.sense_and_act(percept, (0, 0))
        self.assertIn(
            action, ["Up", "Down", "Left", "Right"],
            f"Unexpected action: {action}",
        )

    def test_find_closest_food_returns_path(self):
        """Test 26: find_closest_food returns a non-empty path when food is reachable."""
        self.agent.active_algo = "BFS"
        self.agent.current_percept = {
            "all_food": [(3, 3)], "walls": [], "opponents": [], "toxic_traps": [],
        }
        path = self.agent.find_closest_food(
            (0, 0), [(3, 3)], (5, 5), set()
        )
        self.assertIsInstance(path, list)
        self.assertGreater(len(path), 0, "Expected a non-empty path to reachable food")


# =============================================================
# Runner
# =============================================================

if __name__ == "__main__":
    print("=== IT3012: Intelligent Agents – Full Test Suite ===\n")
    unittest.main(verbosity=2)