import tkinter as tk
import random

# Game configuration settings
WIDTH = 400
HEIGHT = 400
SIZE = 20
BASE_SPEED = 100  # Starting milliseconds per frame
TOTAL_CELLS = (WIDTH // SIZE) * (HEIGHT // SIZE)

class SpeedSnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Snake - Dev Mode")
        self.root.resizable(False, False)
        
        # Game canvas for rendering graphics
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#111111")
        self.canvas.pack()
        
        # UI Status Panel (Length, Speed, Timer)
        status_frame = tk.Frame(root)
        status_frame.pack(pady=5)
        
        self.score_label = tk.Label(status_frame, text="Length: 3", font=("Arial", 10, "bold"))
        self.score_label.pack(side=tk.LEFT, padx=6)
        
        self.speed_label = tk.Label(status_frame, text="Speed: 100%", font=("Arial", 10, "bold"), fg="#ffcc00")
        self.speed_label.pack(side=tk.LEFT, padx=6)
        
        self.timer_label = tk.Label(status_frame, text="Time: 00:00", font=("Arial", 10, "bold"), fg="blue")
        self.timer_label.pack(side=tk.LEFT, padx=6)
        
        # Action Buttons Frame (Start, Reset + Dev Cheat)
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)
        
        self.start_btn = tk.Button(btn_frame, text="Start Game", font=("Arial", 10, "bold"), bg="#4CAF50", fg="white", command=self.start_game)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.restart_btn = tk.Button(btn_frame, text="Reset", font=("Arial", 10, "bold"), bg="#ff4d4d", fg="white", command=self.reset_game)
        self.restart_btn.pack(side=tk.LEFT, padx=5)
        
        self.dev_win_btn = tk.Button(btn_frame, text="Dev: Instant Win", font=("Arial", 10, "bold"), bg="#ffc107", fg="black", command=self.dev_win)
        self.dev_win_btn.pack(side=tk.LEFT, padx=5)
        
        # Keyboard controls (Arrow keys and WASD)
        self.root.bind("<Left>", lambda e: self.change_direction("Left"))
        self.root.bind("<Right>", lambda e: self.change_direction("Right"))
        self.root.bind("<Up>", lambda e: self.change_direction("Up"))
        self.root.bind("<Down>", lambda e: self.change_direction("Down"))
        
        self.root.bind("a", lambda e: self.change_direction("Left"))
        self.root.bind("d", lambda e: self.change_direction("Right"))
        self.root.bind("w", lambda e: self.change_direction("Up"))
        self.root.bind("s", lambda e: self.change_direction("Down"))

        # Initialize board state without auto-running
        self.game_started = False
        self.reset_game()

    def reset_game(self):
        self.canvas.delete(tk.ALL)
        self.snake = [[100, 100], [80, 100], [60, 100]]
        self.direction = "Right"
        self.next_direction = "Right"
        
        # Speed and Timer variables
        self.current_speed_ms = BASE_SPEED
        self.speed_percentage = 100
        self.seconds_elapsed = 0
        self.timer_running = False
        self.game_started = False
        
        # RNG Apple Drop Counter & State
        self.bonus_spawn_timer = 0
        self.next_bonus_target = random.randint(50, 100) 
        self.food = []
        self.bonus_apple = None
        self.bonus_apple_seconds_left = 0
        
        self.create_food()
        self.is_game_over = False
        
        self.score_label.config(text=f"Length: {len(self.snake)}")
        self.speed_label.config(text="Speed: 100%")
        self.timer_label.config(text="Time: 00:00")
        
        self.start_btn.config(state=tk.NORMAL)
        self.draw_elements()
        
        # Draw a "Press Start" helper message on the canvas
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 - 40, 
            text="PRESS 'START GAME' TO BEGIN", fill="#00ffcc", 
            font=("Arial", 12, "bold")
        )

    def start_game(self):
        """Starts the game loop and enables timers."""
        if not self.game_started and not self.is_game_over:
            self.game_started = True
            self.timer_running = True
            self.start_btn.config(state=tk.DISABLED)
            # Redraw to clear the "PRESS START" text
            self.draw_elements()
            self.run_game()

    def create_food(self):
        while not self.food:
            pos = [
                random.randint(0, (WIDTH // SIZE) - 1) * SIZE,
                random.randint(0, (HEIGHT // SIZE) - 1) * SIZE
            ]
            if pos not in self.snake and pos != self.bonus_apple:
                self.food = pos

    def spawn_bonus_apple(self):
        while True:
            pos = [
                random.randint(0, (WIDTH // SIZE) - 1) * SIZE,
                random.randint(0, (HEIGHT // SIZE) - 1) * SIZE
            ]
            if pos not in self.snake and pos != self.food:
                self.bonus_apple = pos
                self.bonus_apple_seconds_left = 5  # Lasts for 5 seconds
                break

    def change_direction(self, new_dir):
        opposites = {"Left": "Right", "Right": "Left", "Up": "Down", "Down": "Up"}
        if opposites.get(new_dir) != self.direction:
            self.next_direction = new_dir

    def run_game(self):
        if self.is_game_over or not self.game_started:
            return
            
        self.bonus_spawn_timer += 1
        frames_per_second = int(1000 / max(10, self.current_speed_ms))
        if self.bonus_spawn_timer % max(1, frames_per_second) == 0 and self.timer_running:
            self.seconds_elapsed += 1
            mins = self.seconds_elapsed // 60
            secs = self.seconds_elapsed % 60
            self.timer_label.config(text=f"Time: {mins:02d}:{secs:02d}")
            
            # Count down bonus apple lifetime if active
            if self.bonus_apple is not None:
                self.bonus_apple_seconds_left -= 1
                if self.bonus_apple_seconds_left <= 0:
                    self.bonus_apple = None
            
        # RNG Bonus Apple drop check (Only ticks if no bonus apple is currently active)
        if self.bonus_apple is None:
            if self.bonus_spawn_timer >= self.next_bonus_target:
                self.spawn_bonus_apple()
                self.bonus_spawn_timer = 0
                self.next_bonus_target = random.randint(50, 100)

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        
        if self.direction == "Left":
            head_x -= SIZE
        elif self.direction == "Right":
            head_x += SIZE
        elif self.direction == "Up":
            head_y -= SIZE
        elif self.direction == "Down":
            head_y += SIZE
            
        new_head = [head_x, head_y]
        
        # Wall Collision = Instant Loss (Reverted)
        if head_x < 0 or head_x >= WIDTH or head_y < 0 or head_y >= HEIGHT:
            self.trigger_game_over("CRASHED INTO WALL!")
            return
            
        # Tail-Chomping Penalty Logic
        if new_head in self.snake:
            hit_index = self.snake.index(new_head)
            self.snake = self.snake[:hit_index]
            self.snake.insert(0, new_head)
        else:
            self.snake.insert(0, new_head)
            
        # Check standard food collision
        ate_food = False
        if new_head == self.food:
            self.food = []
            ate_food = True
            self.create_food()
            
        # Check golden speed-boost apple collision (+5% speed buff)
        if self.bonus_apple and new_head == self.bonus_apple:
            self.bonus_apple = None
            ate_food = True
            
            self.speed_percentage += 5
            self.current_speed_ms = max(20, int(self.current_speed_ms / 1.05))
            self.speed_label.config(text=f"Speed: {self.speed_percentage}%")
                
        if not ate_food:
            self.snake.pop()
            
        self.score_label.config(text=f"Length: {len(self.snake)} / {TOTAL_CELLS}")
        
        # Check Win Condition
        if len(self.snake) >= TOTAL_CELLS:
            self.trigger_win()
            return
            
        self.draw_elements()
        self.root.after(self.current_speed_ms, self.run_game)

    def trigger_win(self):
        self.timer_running = False
        self.is_game_over = True
        self.canvas.create_rectangle(50, 150, 350, 280, fill="black", outline="gold", width=3)
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 - 20, 
            text="🏆 SCREEN FILLED! 🏆", fill="gold", 
            font=("Arial", 18, "bold")
        )
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 + 20, 
            text=f"Final Time: {self.timer_label.cget('text')[6:]} | Speed: {self.speed_percentage}%", fill="white", 
            font=("Arial", 11, "bold")
        )

    def dev_win(self):
        """Developer tool to instantly trigger the winner victory screen."""
        print("⚡ Dev Mode: Instant win triggered.")
        self.trigger_win()

    def trigger_game_over(self, reason):
        self.timer_running = False
        self.is_game_over = True
        self.canvas.create_rectangle(50, 150, 350, 280, fill="black", outline="red", width=3)
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 - 25, 
            text="GAME OVER", fill="red", 
            font=("Arial", 22, "bold")
        )
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 + 10, 
            text=reason, fill="orange", 
            font=("Arial", 11, "bold")
        )
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 + 35, 
            text=f"Final Speed Reached: {self.speed_percentage}%", fill="white", 
            font=("Arial", 11))

    def draw_elements(self):
        self.canvas.delete(tk.ALL)
        
        if self.food:
            self.canvas.create_oval(
                self.food[0], self.food[1], 
                self.food[0] + SIZE, self.food[1] + SIZE, 
                fill="#ff3333", outline="#ff3333"
            )
            
        if self.bonus_apple:
            self.canvas.create_oval(
                self.bonus_apple[0], self.bonus_apple[1], 
                self.bonus_apple[0] + SIZE, self.bonus_apple[1] + SIZE, 
                fill="#ffd700", outline="#fff"
            )
            
        for i, segment in enumerate(self.snake):
            color = "#00ffff" if i == 0 else "#00ff66"
            self.canvas.create_rectangle(
                segment[0], segment[1], 
                segment[0] + SIZE, segment[1] + SIZE, 
                fill=color, outline="#111111"
            )

if __name__ == "__main__":
    root = tk.Tk()
    app = SpeedSnakeGame(root)
    root.mainloop()
