import random
import tkinter as tk


class VisualGridHuntGame:
    """Grid environment for IT3012 Intelligent Agents – Practical 05."""

    def __init__(
        self,
        width=10,
        height=10,
        num_food=10,
        num_opponents=2,
        custom_walls=None,
    ):
        self.width  = width
        self.height = height
        self.agent_pos = [0, 0]

        # ---------------------------------------------------------
        # Walls  (all coordinates clamped to grid bounds)
        # ---------------------------------------------------------

        if custom_walls is not None:
            self.walls = {
                (wx, wy)
                for wx, wy in custom_walls
                if 0 <= wx < width and 0 <= wy < height
            }
        else:
            # Default walls – guaranteed in-bounds for any grid >= 8x8
            candidates = [
                (2, 2), (2, 3), (5, 5), (6, 5), (3, 7),
            ]
            self.walls = {
                (wx, wy)
                for wx, wy in candidates
                if 0 <= wx < width and 0 <= wy < height
            }

        # ---------------------------------------------------------
        # Food  (not on agent start or walls)
        # ---------------------------------------------------------

        self.food_positions = set()
        attempts = 0
        while len(self.food_positions) < num_food and attempts < 10000:
            attempts += 1
            fx = random.randint(0, self.width  - 1)
            fy = random.randint(0, self.height - 1)
            pos = (fx, fy)
            if pos != (0, 0) and pos not in self.walls:
                self.food_positions.add(pos)

        # ---------------------------------------------------------
        # Opponents  (not on agent start, walls, or food)
        # ---------------------------------------------------------

        self.opponents = []
        attempts = 0
        while len(self.opponents) < num_opponents and attempts < 10000:
            attempts += 1
            ox = random.randint(0, self.width  - 1)
            oy = random.randint(0, self.height - 1)
            opp = [ox, oy]
            if (
                tuple(opp) != (0, 0)
                and tuple(opp) not in self.walls
                and tuple(opp) not in self.food_positions
            ):
                self.opponents.append(opp)

        # ---------------------------------------------------------
        # Toxic traps  (not on agent start, walls, food, or opponents)
        # ---------------------------------------------------------

        self.toxic_traps = set()
        num_traps = min(5, width * height // 6)
        attempts = 0
        while len(self.toxic_traps) < num_traps and attempts < 10000:
            attempts += 1
            tx = random.randint(0, self.width  - 1)
            ty = random.randint(0, self.height - 1)
            trap = (tx, ty)
            if (
                trap != (0, 0)
                and trap not in self.walls
                and trap not in self.food_positions
                and list(trap) not in self.opponents
            ):
                self.toxic_traps.add(trap)

        # ---------------------------------------------------------
        # Game state
        # ---------------------------------------------------------

        self.score     = 0
        self.steps     = 0
        self.collision = False

    # ---------------------------------------------------------
    # Perception
    # ---------------------------------------------------------

    def get_percept(self):
        current_pos = tuple(self.agent_pos)

        return {
            # Grid information
            "grid_size": (self.width, self.height),
            "agent_pos": list(self.agent_pos),

            # Search information
            "walls":    list(self.walls),
            "all_food": list(self.food_positions),

            # Hazards
            "toxic_traps": list(self.toxic_traps),
            "opponents":   [list(op) for op in self.opponents],

            # Local perception flags
            "smells_food":  current_pos in self.food_positions,
            "smells_toxin": current_pos in self.toxic_traps,
            "hit_wall":     current_pos in self.walls,

            # Game state
            "score":          self.score,
            "remaining_food": len(self.food_positions),
            "collision":      self.collision,
        }

    # ---------------------------------------------------------
    # Execute Action
    # ---------------------------------------------------------

    def execute_action(self, action):
        self.steps += 1

        new_pos = list(self.agent_pos)

        # Movement
        if action == "Up":
            new_pos[1] = min(self.height - 1, new_pos[1] + 1)
        elif action == "Down":
            new_pos[1] = max(0, new_pos[1] - 1)
        elif action == "Left":
            new_pos[0] = max(0, new_pos[0] - 1)
        elif action == "Right":
            new_pos[0] = min(self.width - 1, new_pos[0] + 1)

        # Wall collision – block movement, deduct score
        if tuple(new_pos) in self.walls:
            self.score -= 5
        else:
            self.agent_pos = new_pos

        current_pos = tuple(self.agent_pos)

        # Collect food
        if current_pos in self.food_positions:
            self.food_positions.remove(current_pos)
            self.score += 20

        # Toxic trap penalty
        if current_pos in self.toxic_traps:
            self.score -= 15

        # Move opponents (random walk, walls blocked)
        for opponent in self.opponents:
            move = random.choice(["Up", "Down", "Left", "Right", "Stay"])
            new_opp = list(opponent)

            if move == "Up"    and new_opp[1] < self.height - 1:
                new_opp[1] += 1
            elif move == "Down"  and new_opp[1] > 0:
                new_opp[1] -= 1
            elif move == "Left"  and new_opp[0] > 0:
                new_opp[0] -= 1
            elif move == "Right" and new_opp[0] < self.width - 1:
                new_opp[0] += 1

            if tuple(new_opp) not in self.walls:
                opponent[0] = new_opp[0]
                opponent[1] = new_opp[1]

            # Collision detection
            if opponent == self.agent_pos:
                self.score -= 50
                self.collision = True

    # ---------------------------------------------------------
    # Game termination
    # ---------------------------------------------------------

    def is_done(self):
        return (
            len(self.food_positions) == 0
            or self.steps >= 200
            or self.collision
        )


# =============================================================
# GUI
# =============================================================

class GridGameGUI:

    CELL_COLORS = {
        "bg":       "#1e293b",   # canvas background
        "empty":    "#0f172a",   # empty cell
        "wall":     "#475569",   # wall
        "food":     "#f59e0b",   # food dot
        "trap":     "#7c3aed",   # toxic trap
        "opponent": "#dc2626",   # opponent
        "agent":    "#22d3ee",   # agent
        "grid_line":"#334155",   # grid lines
    }

    def __init__(
        self,
        root,
        width=12,
        height=12,
        num_food=15,
        num_opponents=2,
        walls=None,
        algorithm="ASTAR",
    ):
        self.root = root
        self.root.title("IT3012 – Practical 05  |  Logic + Search Agent")
        self.root.configure(bg="#0f172a")

        # Environment
        self.env = VisualGridHuntGame(
            width=width,
            height=height,
            num_food=num_food,
            num_opponents=num_opponents,
            custom_walls=walls,
        )

        # Agent
        from agent import SearchAgent
        self.agent = SearchAgent()
        self.agent.active_algo = algorithm

        # --------------------------------------------------
        # Canvas sizing
        # --------------------------------------------------
        max_dim = 580
        self.cell_size = max(
            22,
            min(max_dim // self.env.width, max_dim // self.env.height),
        )
        canvas_w = self.env.width  * self.cell_size
        canvas_h = self.env.height * self.cell_size

        # --------------------------------------------------
        # Header label
        # --------------------------------------------------
        header = tk.Label(
            root,
            text="IT3012 – Intelligent Agents  |  Practical 05",
            font=("Consolas", 13, "bold"),
            bg="#0f172a",
            fg="#38bdf8",
        )
        header.pack(pady=(12, 2))

        # --------------------------------------------------
        # Canvas
        # --------------------------------------------------
        self.canvas = tk.Canvas(
            root,
            width=canvas_w,
            height=canvas_h,
            bg=self.CELL_COLORS["bg"],
            highlightthickness=0,
        )
        self.canvas.pack(padx=16, pady=8)

        # --------------------------------------------------
        # Status label
        # --------------------------------------------------
        self.label = tk.Label(
            root,
            text=(
                f"Algorithm: {algorithm}  |  "
                f"Score: 0  |  Steps: 0  |  Action: –"
            ),
            font=("Consolas", 12),
            bg="#0f172a",
            fg="#94a3b8",
        )
        self.label.pack(pady=4)

        # Legend
        legend = tk.Label(
            root,
            text=(
                "● Agent   ■ Wall   ● Food   ■ Trap   ■ Opponent"
            ),
            font=("Consolas", 10),
            bg="#0f172a",
            fg="#64748b",
        )
        legend.pack(pady=(0, 4))

        # --------------------------------------------------
        # Start button
        # --------------------------------------------------
        self.btn = tk.Button(
            root,
            text="▶  START SIMULATION",
            command=self._start_simulation,
            font=("Consolas", 12, "bold"),
            bg="#0369a1",
            fg="white",
            activebackground="#0284c7",
            activeforeground="white",
            relief="flat",
            padx=24,
            pady=10,
            cursor="hand2",
        )
        self.btn.pack(pady=(4, 16))

        self._draw_grid()

    # ---------------------------------------------------------
    # Grid drawing
    # ---------------------------------------------------------

    def _cell_coords(self, x, y):
        """Convert grid (x,y) → canvas pixel top-left (x1,y1, x2,y2)."""
        x1 = x * self.cell_size
        y1 = (self.env.height - 1 - y) * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        return x1, y1, x2, y2

    def _draw_grid(self):
        self.canvas.delete("all")

        cs  = self.cell_size
        col = self.CELL_COLORS

        # Background cells
        for x in range(self.env.width):
            for y in range(self.env.height):
                x1, y1, x2, y2 = self._cell_coords(x, y)
                fill = col["wall"] if (x, y) in self.env.walls else col["empty"]
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill, outline=col["grid_line"], width=1,
                )

        # Toxic traps
        pad = cs * 0.18
        for tx, ty in self.env.toxic_traps:
            x1, y1, _, _ = self._cell_coords(tx, ty)
            self.canvas.create_rectangle(
                x1 + pad, y1 + pad,
                x1 + cs - pad, y1 + cs - pad,
                fill=col["trap"], outline="#a855f7", width=1,
            )
            # ☠ symbol
            self.canvas.create_text(
                x1 + cs / 2, y1 + cs / 2,
                text="☠", fill="white",
                font=("Arial", max(8, cs // 3)),
            )

        # Food
        pad = cs * 0.22
        for fx, fy in self.env.food_positions:
            x1, y1, _, _ = self._cell_coords(fx, fy)
            self.canvas.create_oval(
                x1 + pad, y1 + pad,
                x1 + cs - pad, y1 + cs - pad,
                fill=col["food"], outline="#d97706", width=1,
            )

        # Opponents
        pad = cs * 0.18
        for ox, oy in self.env.opponents:
            x1, y1, _, _ = self._cell_coords(ox, oy)
            self.canvas.create_rectangle(
                x1 + pad, y1 + pad,
                x1 + cs - pad, y1 + cs - pad,
                fill=col["opponent"], outline="#991b1b", width=1,
            )
            self.canvas.create_text(
                x1 + cs / 2, y1 + cs / 2,
                text="✕", fill="white",
                font=("Arial", max(8, cs // 3)),
            )

        # Agent
        pad = cs * 0.14
        ax, ay = self.env.agent_pos
        x1, y1, _, _ = self._cell_coords(ax, ay)
        self.canvas.create_oval(
            x1 + pad, y1 + pad,
            x1 + cs - pad, y1 + cs - pad,
            fill=col["agent"], outline="#0891b2", width=2,
        )
        self.canvas.create_text(
            x1 + cs / 2, y1 + cs / 2,
            text="A", fill="#0f172a",
            font=("Consolas", max(8, cs // 3), "bold"),
        )

    # ---------------------------------------------------------
    # Simulation loop
    # ---------------------------------------------------------

    def _start_simulation(self):
        self.btn.config(state="disabled", text="⏸  RUNNING…")
        self._step()

    def _step(self):
        if not self.env.is_done():
            percept = self.env.get_percept()
            action  = self.agent.sense_and_act(
                percept, tuple(self.env.agent_pos)
            )
            self.env.execute_action(action)
            self._draw_grid()
            self.label.config(
                text=(
                    f"Algorithm: {self.agent.active_algo}  |  "
                    f"Score: {self.env.score}  |  "
                    f"Steps: {self.env.steps}  |  "
                    f"Food left: {len(self.env.food_positions)}  |  "
                    f"Action: {action}"
                )
            )
            self.root.after(200, self._step)
        else:
            if self.env.collision:
                msg = (
                    f"💥 COLLISION – Game Over!  "
                    f"Final Score: {self.env.score}  |  "
                    f"Steps: {self.env.steps}"
                )
                fg = "#ef4444"
            elif len(self.env.food_positions) == 0:
                msg = (
                    f"✅ All food collected!  "
                    f"Algorithm: {self.agent.active_algo}  |  "
                    f"Final Score: {self.env.score}  |  "
                    f"Steps: {self.env.steps}"
                )
                fg = "#22c55e"
            else:
                msg = (
                    f"⏱ Step limit reached.  "
                    f"Algorithm: {self.agent.active_algo}  |  "
                    f"Final Score: {self.env.score}  |  "
                    f"Steps: {self.env.steps}"
                )
                fg = "#f59e0b"

            self.label.config(text=msg, fg=fg)
            self.btn.config(state="normal", text="▶  START SIMULATION")


# =============================================================
# Entry point
# =============================================================

if __name__ == "__main__":

    root = tk.Tk()

    ALGORITHM = "ASTAR"   # BFS | DFS | UCS | ASTAR

    app = GridGameGUI(
        root,
        width=12,
        height=12,
        num_food=15,
        num_opponents=2,
        algorithm=ALGORITHM,
    )

    root.mainloop()