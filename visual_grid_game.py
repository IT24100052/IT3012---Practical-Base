# visual_grid_game.py

import random
import tkinter as tk

from agent import SearchAgent


class VisualGridHuntGame:
    """
    Grid environment for the IT3012 Search Agent practical.
    """

    def __init__(
        self,
        width=12,
        height=12,
        num_food=15,
        num_opponents=0,
        custom_walls=None
    ):
        self.width = width
        self.height = height
        self.agent_pos = [0, 0]

        if custom_walls is not None:
            self.walls = set(custom_walls)
        else:
            self.walls = {
                (2, 2),
                (2, 3),
                (5, 5),
                (6, 5),
                (3, 7)
            }

        # Generate food positions.
        self.food_positions = set()

        while len(self.food_positions) < num_food:

            fx = random.randint(
                0,
                self.width - 1
            )

            fy = random.randint(
                0,
                self.height - 1
            )

            position = (fx, fy)

            if (
                position != (0, 0)
                and position not in self.walls
            ):
                self.food_positions.add(position)

        # Generate opponents.
        self.opponents = []

        while len(self.opponents) < num_opponents:

            ox = random.randint(
                0,
                self.width - 1
            )

            oy = random.randint(
                0,
                self.height - 1
            )

            opponent = [ox, oy]

            if (
                tuple(opponent) != (0, 0)
                and tuple(opponent) not in self.walls
                and tuple(opponent) not in self.food_positions
            ):
                self.opponents.append(opponent)

        # Generate toxic traps.
        self.toxic_traps = set()

        while len(self.toxic_traps) < 5:

            tx = random.randint(
                0,
                self.width - 1
            )

            ty = random.randint(
                0,
                self.height - 1
            )

            trap = (tx, ty)

            if (
                trap != (0, 0)
                and trap not in self.walls
                and trap not in self.food_positions
                and list(trap) not in self.opponents
            ):
                self.toxic_traps.add(trap)

        self.score = 0
        self.steps = 0
        self.collision = False

    def get_percept(self) -> dict:
        """
        Return the environment state to the agent.
        """

        x, y = self.agent_pos

        next_cell = (
            x,
            y + 1
        )

        wall_ahead = (
            next_cell in self.walls
            or next_cell[1] >= self.height
        )

        return {
            "position": (x, y),

            "food_positions": list(
                self.food_positions
            ),

            "wall_positions": list(
                self.walls
            ),

            "food_here": (
                x,
                y
            ) in self.food_positions,

            "toxin_here": (
                x,
                y
            ) in self.toxic_traps,

            "wall_ahead": wall_ahead,

            # Global state exposed to the SearchAgent.
            "grid_size": (
                self.width,
                self.height
            ),

            "walls": list(
                self.walls
            ),

            "all_food": list(
                self.food_positions
            )
        }

    def execute_action(self, action: str):
        """
        Execute one movement action.
        """

        self.steps += 1

        new_pos = list(
            self.agent_pos
        )

        if action == "Up":

            new_pos[1] = min(
                self.height - 1,
                new_pos[1] + 1
            )

        elif action == "Down":

            new_pos[1] = max(
                0,
                new_pos[1] - 1
            )

        elif action == "Left":

            new_pos[0] = max(
                0,
                new_pos[0] - 1
            )

        elif action == "Right":

            new_pos[0] = min(
                self.width - 1,
                new_pos[0] + 1
            )

        # Wall handling.
        if tuple(new_pos) in self.walls:

            self.score -= 5

        else:

            self.agent_pos = new_pos

        current_position = tuple(
            self.agent_pos
        )

        # Food collection.
        if current_position in self.food_positions:

            self.food_positions.remove(
                current_position
            )

            self.score += 20

        # Toxic trap.
        if current_position in self.toxic_traps:

            self.score -= 15

        # Move opponents.
        for opponent in self.opponents:

            move = random.choice(
                [
                    "Up",
                    "Down",
                    "Left",
                    "Right",
                    "Stay"
                ]
            )

            if (
                move == "Up"
                and opponent[1] < self.height - 1
            ):
                opponent[1] += 1

            elif (
                move == "Down"
                and opponent[1] > 0
            ):
                opponent[1] -= 1

            elif (
                move == "Left"
                and opponent[0] > 0
            ):
                opponent[0] -= 1

            elif (
                move == "Right"
                and opponent[0] < self.width - 1
            ):
                opponent[0] += 1

            if opponent == self.agent_pos:

                self.score -= 50
                self.collision = True

    def is_done(self) -> bool:
        """
        Determine whether the simulation is finished.
        """

        return (
            len(self.food_positions) == 0
            or self.steps >= 60
            or self.collision
        )


class GridGameGUI:
    """
    Tkinter interface for the Search Agent.
    """

    def __init__(
        self,
        root,
        width=12,
        height=12,
        num_food=15,
        num_opponents=0,
        walls=None
    ):
        self.root = root

        self.root.title(
            "IT3012 - Search Agent Grid Hunt"
        )

        self.env = VisualGridHuntGame(
            width=width,
            height=height,
            num_food=num_food,
            num_opponents=num_opponents,
            custom_walls=walls
        )

        # Change this to BFS, DFS, or UCS.
        self.agent = SearchAgent(
            algorithm="BFS"
        )

        max_canvas_dim = 600

        self.cell_size = max(
            20,
            min(
                max_canvas_dim // self.env.width,
                max_canvas_dim // self.env.height
            )
        )

        canvas_width = (
            self.env.width
            * self.cell_size
        )

        canvas_height = (
            self.env.height
            * self.cell_size
        )

        self.canvas = tk.Canvas(
            root,
            width=canvas_width,
            height=canvas_height,
            bg="white"
        )

        self.canvas.pack()

        self.label = tk.Label(
            root,
            text="Score: 0 | Steps: 0",
            font=("Arial", 14)
        )

        self.label.pack(
            pady=10
        )

        self.btn = tk.Button(
            root,
            text="Start Simulation",
            command=self.run_loop,
            font=("Arial", 12),
            bg="#000066",
            fg="white"
        )

        self.btn.pack(
            pady=5
        )

        self.draw_grid()

    def draw_grid(self):
        """
        Draw the current environment.
        """

        self.canvas.delete("all")

        # Draw grid.
        for x in range(self.env.width):

            for y in range(self.env.height):

                x1 = (
                    x
                    * self.cell_size
                )

                y1 = (
                    self.env.height
                    - 1
                    - y
                ) * self.cell_size

                x2 = (
                    x1
                    + self.cell_size
                )

                y2 = (
                    y1
                    + self.cell_size
                )

                if (x, y) in self.env.walls:

                    color = "#64748b"

                else:

                    color = "#f1f5f9"

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=color,
                    outline="#cbd5e1"
                )

                if (
                    self.cell_size >= 40
                    and (x, y) in self.env.walls
                ):

                    self.canvas.create_text(
                        x1 + self.cell_size / 2,
                        y1 + self.cell_size / 2,
                        text="W",
                        fill="white",
                        font=(
                            "Arial",
                            8,
                            "bold"
                        )
                    )

        # Draw toxic traps.
        for tx, ty in self.env.toxic_traps:

            offset = (
                self.cell_size
                * 0.2
            )

            x1 = (
                tx
                * self.cell_size
                + offset
            )

            y1 = (
                (
                    self.env.height
                    - 1
                    - ty
                )
                * self.cell_size
                + offset
            )

            self.canvas.create_rectangle(
                x1,
                y1,
                x1 + self.cell_size * 0.6,
                y1 + self.cell_size * 0.6,
                fill="purple",
                outline="black"
            )

        # Draw food.
        for fx, fy in self.env.food_positions:

            offset = (
                self.cell_size
                * 0.25
            )

            x1 = (
                fx
                * self.cell_size
                + offset
            )

            y1 = (
                (
                    self.env.height
                    - 1
                    - fy
                )
                * self.cell_size
                + offset
            )

            self.canvas.create_oval(
                x1,
                y1,
                x1 + self.cell_size * 0.5,
                y1 + self.cell_size * 0.5,
                fill="#f59e0b",
                outline="#d97706"
            )

        # Draw opponents.
        for ox, oy in self.env.opponents:

            offset = (
                self.cell_size
                * 0.2
            )

            x1 = (
                ox
                * self.cell_size
                + offset
            )

            y1 = (
                (
                    self.env.height
                    - 1
                    - oy
                )
                * self.cell_size
                + offset
            )

            self.canvas.create_rectangle(
                x1,
                y1,
                x1 + self.cell_size * 0.6,
                y1 + self.cell_size * 0.6,
                fill="#990000",
                outline="#7a0000"
            )

        # Draw agent.
        ax, ay = self.env.agent_pos

        offset = (
            self.cell_size
            * 0.15
        )

        x1 = (
            ax
            * self.cell_size
            + offset
        )

        y1 = (
            (
                self.env.height
                - 1
                - ay
            )
            * self.cell_size
            + offset
        )

        self.canvas.create_oval(
            x1,
            y1,
            x1 + self.cell_size * 0.7,
            y1 + self.cell_size * 0.7,
            fill="#000066",
            outline="#1e3a8a"
        )

    def run_loop(self):
        """
        Start the simulation.
        """

        self.btn.config(
            state="disabled"
        )

        def step():

            if not self.env.is_done():

                percept = (
                    self.env.get_percept()
                )

                action = (
                    self.agent.sense_and_act(
                        percept
                    )
                )

                self.env.execute_action(
                    action
                )

                self.draw_grid()

                self.label.config(
                    text=(
                        f"Algorithm: "
                        f"{self.agent.active_algo} | "
                        f"Score: "
                        f"{self.env.score} | "
                        f"Steps: "
                        f"{self.env.steps} | "
                        f"Action: "
                        f"{action}"
                    )
                )

                self.root.after(
                    250,
                    step
                )

            else:

                if self.env.collision:

                    message = (
                        "Collision! Game Over! | "
                        f"Algorithm: "
                        f"{self.agent.active_algo} | "
                        f"Final Score: "
                        f"{self.env.score}"
                    )

                else:

                    message = (
                        "Finished! | "
                        f"Algorithm: "
                        f"{self.agent.active_algo} | "
                        f"Final Score: "
                        f"{self.env.score}"
                    )

                self.label.config(
                    text=message
                )

                self.btn.config(
                    state="normal"
                )

        step()


if __name__ == "__main__":

    root = tk.Tk()

    app = GridGameGUI(
        root,
        width=12,
        height=12,
        num_food=15,
        num_opponents=0
    )

    root.mainloop()