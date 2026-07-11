import tkinter as tk
import random
import os

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

# Game Constants
WIDTH = 800
HEIGHT = 600

# Colors
BG_COLOR = "#1e1e2e"       # Dark background
BAT_COLOR = "#00e5ff"      # Neon Cyan
BALL_COLOR = "#ff007f"     # Deep Pink / Neon Pink
TEXT_COLOR = "#ffffff"     # White
BTN_COLOR = "#313244"      # Dark Gray
BTN_HOVER = "#45475a"      # Lighter Gray

class BallBatGame:
    def __init__(self, root):
        self.root = root
        self.root.title("The Ball Bat Game")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)
        self.root.config(bg=BG_COLOR)
        
        if PYGAME_AVAILABLE:
            pygame.mixer.init()
            
        # Game Settings Variables
        self.is_fullscreen = False
        self.target_fps = 60
        self.frame_delay = 1000 // self.target_fps
        
        # Setup Canvas
        self.canvas = tk.Canvas(self.root, width=WIDTH, height=HEIGHT, bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack(expand=True)
        
        # Key states for smooth movement
        self.left_pressed = False
        self.right_pressed = False
        
        # Bind inputs
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.canvas.bind("<Button-1>", self.on_mouse_click)
        self.canvas.bind("<Motion>", self.on_mouse_move) # For button hover effects
        
        # Game Variables
        self.state = "MENU" # MENU, COUNTDOWN, PLAYING, GAMEOVER
        self.ball = None
        self.bat = None
        self.score = 0
        self.ball_dx = 0
        self.ball_dy = 0
        self.bat_speed = 8
        self.speed_multiplier = 1.0
        
        # High Score Setup
        self.highscore_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")
        self.high_score = self.load_high_score()
        
        self.draw_menu()

    def load_high_score(self):
        try:
            with open(self.highscore_file, "r") as f:
                return int(f.read())
        except (FileNotFoundError, ValueError):
            return 0

    def save_high_score(self):
        try:
            with open(self.highscore_file, "w") as f:
                f.write(str(self.high_score))
        except Exception as e:
            print(f"Error saving high score: {e}")

    # ==========================
    # INPUT HANDLING
    # ==========================
    def on_key_press(self, event):
        if event.keysym == "Left":
            self.left_pressed = True
        elif event.keysym == "Right":
            self.right_pressed = True

    def on_key_release(self, event):
        if event.keysym == "Left":
            self.left_pressed = False
        elif event.keysym == "Right":
            self.right_pressed = False
            
    def on_mouse_click(self, event):
        if self.state in ["MENU", "GAMEOVER", "SETTINGS"]:
            # Check if clicked on a button (using tags)
            items = self.canvas.find_withtag("current")
            for item in items:
                tags = self.canvas.gettags(item)
                if "btn_play" in tags:
                    self.start_countdown_sequence()
                elif "btn_settings" in tags:
                    self.draw_settings()
                elif "btn_fullscreen" in tags:
                    self.toggle_fullscreen()
                elif "btn_fps" in tags:
                    self.toggle_fps()
                elif "btn_back" in tags:
                    self.draw_menu()
                elif "btn_exit" in tags:
                    self.root.destroy()
                    
    def on_mouse_move(self, event):
        # Change cursor and button color on hover
        if self.state in ["MENU", "GAMEOVER", "SETTINGS"]:
            items = self.canvas.find_withtag("current")
            hover_btn = False
            for item in items:
                tags = self.canvas.gettags(item)
                if any(btn_tag in tags for btn_tag in ["btn_play", "btn_exit", "btn_settings", "btn_fullscreen", "btn_fps", "btn_back"]):
                    hover_btn = True
                    self.canvas.itemconfig(item, fill=BTN_HOVER)
                else:
                    # Reset colors for all buttons if not hovering
                    self.reset_button_colors()
            
            if hover_btn:
                self.canvas.config(cursor="hand2")
            else:
                self.canvas.config(cursor="")
                self.reset_button_colors()

    def reset_button_colors(self):
        for item in self.canvas.find_withtag("btn_bg"):
            self.canvas.itemconfig(item, fill=BTN_COLOR)

    # ==========================
    # SCREENS & MENUS
    # ==========================
    def draw_menu(self):
        self.state = "MENU"
        self.canvas.delete("all")
        
        # Title
        self.canvas.create_text(WIDTH/2, HEIGHT/4, text="THE BALL BAT GAME!", 
                                font=("Helvetica", 40, "bold"), fill=BAT_COLOR, tags="menu_text")
        
        # Play Button
        self.create_button(WIDTH/2, HEIGHT/2 - 20, 200, 50, "PLAY", "btn_play")
        
        # Settings Button
        self.create_button(WIDTH/2, HEIGHT/2 + 50, 200, 50, "SETTINGS", "btn_settings")
        
        # Exit Button
        self.create_button(WIDTH/2, HEIGHT/2 + 120, 200, 50, "EXIT", "btn_exit")
        
        # Show High Score and Last Score
        score_text = f"High Score: {self.high_score}"
        if hasattr(self, 'score') and self.score > 0:
            score_text += f"   |   Last Score: {self.score}"
            
        self.canvas.create_text(WIDTH/2, HEIGHT/3 - 10, text=score_text, 
                                font=("Helvetica", 18), fill=TEXT_COLOR, tags="menu_text")

    def draw_settings(self):
        self.state = "SETTINGS"
        self.canvas.delete("all")
        
        # Title
        self.canvas.create_text(WIDTH/2, HEIGHT/4, text="SETTINGS", 
                                font=("Helvetica", 40, "bold"), fill=BAT_COLOR)
        
        # Fullscreen Toggle
        fs_text = "FULLSCREEN: ON" if self.is_fullscreen else "FULLSCREEN: OFF"
        self.create_button(WIDTH/2, HEIGHT/2 - 20, 250, 50, fs_text, "btn_fullscreen")
        
        # FPS Toggle
        fps_text = f"FPS: {self.target_fps}"
        self.create_button(WIDTH/2, HEIGHT/2 + 50, 250, 50, fps_text, "btn_fps")
        
        # Back Button
        self.create_button(WIDTH/2, HEIGHT/2 + 120, 200, 50, "BACK", "btn_back")

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        self.draw_settings() # Redraw to update button text

    def toggle_fps(self):
        self.target_fps = 120 if self.target_fps == 60 else 60
        self.frame_delay = 1000 // self.target_fps
        self.draw_settings() # Redraw to update button text

    def create_button(self, x, y, w, h, text, tag):
        x1, y1 = x - w/2, y - h/2
        x2, y2 = x + w/2, y + h/2
        # Background rect
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=BTN_COLOR, outline=BAT_COLOR, width=2, 
                                     tags=(tag, "btn_bg"))
        # Text
        self.canvas.create_text(x, y, text=text, font=("Helvetica", 18, "bold"), fill=TEXT_COLOR, 
                                tags=(tag, "btn_text"))

    def start_countdown_sequence(self):
        self.state = "COUNTDOWN"
        self.canvas.delete("all")
        self.canvas.config(cursor="")
        
        if PYGAME_AVAILABLE:
            try:
                # แก้ไขตรงนี้: ให้โค้ดหาที่อยู่ของไฟล์แบบเจาะจงโฟลเดอร์ปัจจุบัน
                current_dir = os.path.dirname(os.path.abspath(__file__))
                sound_path = os.path.join(current_dir, "mariostart.mp3")
                pygame.mixer.music.load(sound_path)
                pygame.mixer.music.play()
            except Exception as e:
                print(f"Error playing sound: {e}")
                
        self.do_countdown(3)
        
    def do_countdown(self, count):
        self.canvas.delete("countdown_text")
        
        if count > 0:
            text = f"Start in {count}..."
            color = TEXT_COLOR
            # Schedule next count in 1000ms (1 second)
            self.root.after(1000, self.do_countdown, count - 1)
        else:
            text = "GO!"
            color = BAT_COLOR
            # Schedule game start in 500ms
            self.root.after(500, self.start_game)
            
        self.canvas.create_text(WIDTH/2, HEIGHT/2, text=text, 
                                font=("Helvetica", 50, "bold"), fill=color, tags="countdown_text")

    # ==========================
    # GAME LOGIC
    # ==========================
    def start_game(self):
        self.state = "PLAYING"
        self.canvas.delete("all")
        
        # Reset variables
        self.score = 0
        self.speed_multiplier = 1.0
        
        # Create Bat (Paddle) - Made it smaller to be "hard"
        bat_width = 100
        bat_height = 15
        x = WIDTH / 2 - bat_width / 2
        y = HEIGHT - 50
        self.bat = self.canvas.create_rectangle(x, y, x + bat_width, y + bat_height, 
                                                fill=BAT_COLOR, outline="")
        
        # Create Ball
        ball_radius = 10
        bx = WIDTH / 2 - ball_radius
        by = HEIGHT / 2 - ball_radius
        self.ball = self.canvas.create_oval(bx, by, bx + ball_radius*2, by + ball_radius*2, 
                                            fill=BALL_COLOR, outline="")
        
        # Initial ball velocity (Randomize starting direction slightly)
        directions = [-4, 4]
        self.ball_dx = random.choice(directions)
        self.ball_dy = -4 # Starts going up
        
        # Create Score Text
        self.score_text = self.canvas.create_text(50, 30, text=f"Score: {self.score}", 
                                                  font=("Helvetica", 16, "bold"), fill=TEXT_COLOR)
        
        # Start game loop
        self.game_loop()

    def game_loop(self):
        if self.state != "PLAYING":
            return
            
        self.move_bat()
        self.move_ball()
        self.check_collisions()
        
        # Schedule the next frame for smooth animation instead of time.sleep()
        self.root.after(self.frame_delay, self.game_loop)
        
    def move_bat(self):
        # Smooth movement based on boolean flags, not raw keyboard repeat rates
        coords = self.canvas.coords(self.bat)
        if not coords: return
        
        left_x = coords[0]
        right_x = coords[2]
        
        # Scale movement based on framerate to keep speed consistent
        scale = 60 / self.target_fps
        actual_bat_speed = self.bat_speed * scale
        
        if self.left_pressed and left_x > 0:
            self.canvas.move(self.bat, -actual_bat_speed, 0)
        if self.right_pressed and right_x < WIDTH:
            self.canvas.move(self.bat, actual_bat_speed, 0)

    def move_ball(self):
        # Move ball by current velocity multiplied by speed and framerate scale
        scale = 60 / self.target_fps
        dx = self.ball_dx * self.speed_multiplier * scale
        dy = self.ball_dy * self.speed_multiplier * scale
        self.canvas.move(self.ball, dx, dy)

    def check_collisions(self):
        ball_coords = self.canvas.coords(self.ball)
        bat_coords = self.canvas.coords(self.bat)
        
        if not ball_coords or not bat_coords: return
        
        bx1, by1, bx2, by2 = ball_coords
        bat_x1, bat_y1, bat_x2, bat_y2 = bat_coords
        
        # 1. Wall Collisions
        if bx1 <= 0: # Hit Left wall
            self.ball_dx = abs(self.ball_dx)
        elif bx2 >= WIDTH: # Hit Right wall
            self.ball_dx = -abs(self.ball_dx)
            
        if by1 <= 0: # Hit Top wall
            self.ball_dy = abs(self.ball_dy)
            
        # 2. Bottom Wall (Game Over)
        if by2 >= HEIGHT:
            self.game_over()
            return
            
        # 3. Bat Collision (The "Hard" logic)
        # Check if ball is overlapping bat bounds
        if by2 >= bat_y1 and by1 <= bat_y2 and bx2 >= bat_x1 and bx1 <= bat_x2:
            # Make sure it only bounces if it's actually falling down
            if self.ball_dy > 0: 
                self.ball_dy = -abs(self.ball_dy)
                self.score += 1
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                
                # Make game harder - increase speed!
                if self.score % 3 == 0:
                    self.speed_multiplier += 0.15 
                
                # Add "English" / Angle based on where it hit the paddle
                paddle_center = (bat_x1 + bat_x2) / 2
                ball_center = (bx1 + bx2) / 2
                offset = (ball_center - paddle_center) / ((bat_x2 - bat_x1) / 2)
                
                # Adjust horizontal speed based on where it hit the paddle (max 6)
                self.ball_dx = self.ball_dx + (offset * 3)
                # Cap the horizontal speed so it doesn't go completely flat
                if self.ball_dx > 7: self.ball_dx = 7
                if self.ball_dx < -7: self.ball_dx = -7

    def game_over(self):
        self.state = "GAMEOVER"
        self.canvas.delete("all")
        
        # High Score Logic
        is_new_high_score = False
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
            is_new_high_score = True
        
        self.canvas.create_text(WIDTH/2, HEIGHT/3, text="GAME OVER", 
                                font=("Helvetica", 50, "bold"), fill=BALL_COLOR)
        
        self.canvas.create_text(WIDTH/2, HEIGHT/2 - 20, text=f"Final Score: {self.score}", 
                                font=("Helvetica", 30), fill=TEXT_COLOR)
                                
        if is_new_high_score:
            self.canvas.create_text(WIDTH/2, HEIGHT/2 + 20, text="NEW HIGH SCORE!", 
                                    font=("Helvetica", 20, "bold"), fill="#ffff00") # Yellow text
        else:
            self.canvas.create_text(WIDTH/2, HEIGHT/2 + 20, text=f"High Score: {self.high_score}", 
                                    font=("Helvetica", 20), fill=TEXT_COLOR)
                                
        self.create_button(WIDTH/2, HEIGHT/2 + 90, 200, 50, "MAIN MENU", "btn_play") # Re-uses start logic
        self.create_button(WIDTH/2, HEIGHT/2 + 160, 200, 50, "EXIT", "btn_exit")

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = BallBatGame(root)
    root.mainloop()
