import random
from js import document, console, window, setTimeout, Audio
from pyodide.ffi import create_proxy


class MazeGame:
    def __init__(self):
        self.level = 1
        self.moves = 0
        self.best_level = 1
        self.best_moves = 0
        self.levels_completed = 0
        self.player_pos = [0, 0]
        self.exit_pos = [0, 0]
        self.maze = []
        self.maze_size = 0
        self.game_over = False

        # Initialize sound effects
        self.init_sounds()

        # Hide preloader first
        self.hide_preloader()

        # Set up event listeners
        document.getElementById(
            "new-game-btn").addEventListener("click", create_proxy(lambda e: self.new_game()))
        # document.getElementById(
        #     "prev-level-btn").addEventListener("click", create_proxy(lambda e: self.prev_level()))
        document.getElementById(
            "next-level-btn").addEventListener("click", create_proxy(lambda e: self.next_level()))
        window.addEventListener(
            "keydown", create_proxy(self.handle_keydown))

        # Button controls
        document.getElementById(
            "up-btn").addEventListener("click", create_proxy(lambda e: self.move_player('up')))
        document.getElementById(
            "down-btn").addEventListener("click", create_proxy(lambda e: self.move_player('down')))
        document.getElementById(
            "left-btn").addEventListener("click", create_proxy(lambda e: self.move_player('left')))
        document.getElementById("right-btn").addEventListener("click",
                                                              create_proxy(lambda e: self.move_player('right')))

        # Initialize game
        self.new_game()

    def hide_preloader(self):
        """Hide the preloader when PyScript is ready"""
        document.body.classList.add('pyscript-ready')

    def init_sounds(self):
        """Initialize sound effects using Web Audio API and synthetic sounds"""
        try:
            # Create audio context
            from js import window
            AudioContext = window.AudioContext or window.webkitAudioContext
            self.audio_context = AudioContext.new()
            
            # Sound settings
            self.sounds_enabled = True
            console.log("Audio initialized successfully")
        except Exception as e:
            console.log(f"Audio initialization failed: {e}")
            self.sounds_enabled = False

    def play_sound(self, sound_type):
        """Play sound effect using Web Audio API"""
        if not self.sounds_enabled or not hasattr(self, 'audio_context'):
            return
            
        try:
            # Create oscillator for synthetic sounds
            oscillator = self.audio_context.createOscillator()
            gain_node = self.audio_context.createGain()
            
            # Connect audio nodes
            oscillator.connect(gain_node)
            gain_node.connect(self.audio_context.destination)
            
            # Set sound parameters based on type
            current_time = self.audio_context.currentTime
            
            if sound_type == "move":
                # Pleasant bell-like sound for movement
                oscillator.frequency.setValueAtTime(880, current_time)  # A5 note
                oscillator.type = "sine"
                gain_node.gain.setValueAtTime(0.3, current_time)
                gain_node.gain.exponentialRampToValueAtTime(0.01, current_time + 0.2)
                oscillator.start(current_time)
                oscillator.stop(current_time + 0.2)
                
            elif sound_type == "win":
                # Victory fanfare - ascending notes
                frequencies = [523, 659, 784, 1047]  # C5, E5, G5, C6
                for i, freq in enumerate(frequencies):
                    osc = self.audio_context.createOscillator()
                    gain = self.audio_context.createGain()
                    osc.connect(gain)
                    gain.connect(self.audio_context.destination)
                    
                    start_time = current_time + (i * 0.15)
                    osc.frequency.setValueAtTime(freq, start_time)
                    osc.type = "sine"
                    gain.gain.setValueAtTime(0.4, start_time)
                    gain.gain.exponentialRampToValueAtTime(0.01, start_time + 0.4)
                    osc.start(start_time)
                    osc.stop(start_time + 0.4)
                    
            elif sound_type == "level_up":
                # Level up sound - quick ascending scale
                frequencies = [262, 330, 392, 523]  # C4, E4, G4, C5
                for i, freq in enumerate(frequencies):
                    osc = self.audio_context.createOscillator()
                    gain = self.audio_context.createGain()
                    osc.connect(gain)
                    gain.connect(self.audio_context.destination)
                    
                    start_time = current_time + (i * 0.1)
                    osc.frequency.setValueAtTime(freq, start_time)
                    osc.type = "sine"
                    gain.gain.setValueAtTime(0.3, start_time)
                    gain.gain.exponentialRampToValueAtTime(0.01, start_time + 0.3)
                    osc.start(start_time)
                    osc.stop(start_time + 0.2)
                    
            elif sound_type == "hit_wall":
                # Low thud for hitting wall
                oscillator.frequency.setValueAtTime(150, current_time)
                oscillator.type = "sawtooth"
                gain_node.gain.setValueAtTime(0.3, current_time)
                gain_node.gain.exponentialRampToValueAtTime(0.01, current_time + 0.3)
                oscillator.start(current_time)
                oscillator.stop(current_time + 0.3)
                
        except Exception as e:
            console.log(f"Sound playback error: {e}")

    def generate_maze(self):
        # Determine maze size based on level
        self.maze_size = 5 + self.level * 2
        if self.maze_size > 15:
            self.maze_size = 15

        # Initialize maze with walls
        self.maze = [['wall' for _ in range(
            self.maze_size)] for _ in range(self.maze_size)]

        # Generate paths using randomized DFS
        self._generate_paths(0, 0)

        # Set player and exit positions
        self.player_pos = [0, 0]
        self.exit_pos = [self.maze_size - 1, self.maze_size - 1]

        # Ensure exit is open
        self.maze[self.exit_pos[0]][self.exit_pos[1]] = 'path'

    def _generate_paths(self, row, col):
        # Mark current cell as path
        self.maze[row][col] = 'path'

        # Define possible directions (right, down, left, up)
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        random.shuffle(directions)

        for dr, dc in directions:
            new_row, new_col = row + dr * 2, col + dc * 2

            # Check if new cell is within bounds
            if 0 <= new_row < self.maze_size and 0 <= new_col < self.maze_size:
                if self.maze[new_row][new_col] == 'wall':
                    # Carve path to new cell
                    self.maze[row + dr][col + dc] = 'path'
                    self._generate_paths(new_row, new_col)

    def new_game(self):
        self.level = 1
        self.moves = 0
        self.game_over = False
        self.generate_maze()
        self.update_display()

    def prev_level(self):
        if self.level > 1:
            self.level -= 1
            self.moves = 0
            self.game_over = False
            self.generate_maze()
            self.update_display()

    def next_level(self):
        if not self.game_over:
            # Only allow moving to next level if current level is completed
            return

        # Play level up sound
        self.play_sound("level_up")

        self.level += 1
        if self.level > 10:
            self.level = 10

        self.moves = 0
        self.game_over = False
        self.generate_maze()
        self.update_display()

    def move_player(self, direction):
        if self.game_over:
            return

        new_row, new_col = self.player_pos[0], self.player_pos[1]

        if direction == 'up' and new_row > 0:
            new_row -= 1
        elif direction == 'down' and new_row < self.maze_size - 1:
            new_row += 1
        elif direction == 'left' and new_col > 0:
            new_col -= 1
        elif direction == 'right' and new_col < self.maze_size - 1:
            new_col += 1
        else:
            return  # Invalid move

        # Check if path is clear
        if self.maze[new_row][new_col] == 'path':
            self.player_pos = [new_row, new_col]
            self.moves += 1
            
            # Play move sound
            self.play_sound("move")

            # Check for win condition
            if self.player_pos == self.exit_pos:
                self.game_over = True
                self.levels_completed += 1

                # Update best stats
                if self.level > self.best_level:
                    self.best_level = self.level
                if self.moves < self.best_moves or self.best_moves == 0:
                    self.best_moves = self.moves

                # Play win sound
                self.play_sound("win")

                # Show win modal
                self.show_win_modal()

            self.update_display()
        else:
            # Hit a wall - play hit sound
            self.play_sound("hit_wall")

    def handle_keydown(self, event):
        key = event.key
        if key == 'ArrowUp':
            self.move_player('up')
        elif key == 'ArrowDown':
            self.move_player('down')
        elif key == 'ArrowLeft':
            self.move_player('left')
        elif key == 'ArrowRight':
            self.move_player('right')

    def get_level_difficulty(self):
        if self.level <= 3:
            return ("Beginner", "bg-green-500/20", "text-green-400")
        elif self.level <= 6:
            return ("Intermediate", "bg-yellow-500/20", "text-yellow-400")
        elif self.level <= 9:
            return ("Advanced", "bg-orange-500/20", "text-orange-400")
        else:
            return ("Expert", "bg-red-500/20", "text-red-400")

    def update_display(self):
        # Update level and moves display
        document.getElementById(
            "level-display").textContent = str(self.level)
        document.getElementById(
            "moves-display").textContent = str(self.moves)

        # Update stats
        document.getElementById(
            "best-level").textContent = str(self.best_level)
        document.getElementById(
            "best-moves").textContent = str(self.best_moves)
        document.getElementById(
            "levels-completed").textContent = str(self.levels_completed)

        # Update level badge
        difficulty, badge_class, text_class = self.get_level_difficulty()
        level_badge = document.querySelector('.level-badge')
        if level_badge:
            level_badge.textContent = difficulty
            level_badge.className = f"level-badge {badge_class} {text_class}"

        # Render maze
        maze_container = document.getElementById("maze-container")
        maze_container.innerHTML = ''
        maze_container.style.gridTemplateColumns = f'repeat({self.maze_size}, minmax(0, 1fr))'

        for row in range(self.maze_size):
            for col in range(self.maze_size):
                cell = document.createElement("div")
                cell.className = "maze-cell w-8 h-8 md:w-10 md:h-10 rounded"

                # Set cell type
                if [row, col] == self.player_pos:
                    cell.classList.add(
                        "player", "bg-green-500", "rounded-full")
                    # Add player icon
                    player_icon = document.createElement("i")
                    player_icon.className = "fas fa-user text-xs text-white"
                    cell.appendChild(player_icon)
                elif [row, col] == self.exit_pos:
                    cell.classList.add("exit", "bg-red-500", "rounded-lg")
                    # Add exit icon
                    exit_icon = document.createElement("i")
                    exit_icon.className = "fas fa-flag text-xs text-white"
                    cell.appendChild(exit_icon)
                elif self.maze[row][col] == 'path':
                    cell.classList.add("path", "bg-slate-800")
                else:
                    cell.classList.add("wall", "bg-slate-700")

                maze_container.appendChild(cell)

        # Show win message if game over (old inline method - will be replaced by modal)
        # Commenting out the old win message display as we now use modal
        # if self.game_over:
        #     win_message = document.createElement("div")
        #     win_message.className = "win-message col-span-full text-center py-4"
        #     win_message.innerHTML = f"""
        #                 <div class="bg-green-500/20 backdrop-blur-sm rounded-xl p-4 max-w-md mx-auto">
        #                     <h3 class="text-2xl font-bold text-green-400 mb-2">Level {self.level} Completed!</h3>
        #                     <p class="text-slate-200">You reached the exit in {self.moves} moves.</p>
        #                     <p class="text-slate-300 mt-2">Click "Next Level" to continue.</p>
        #                 </div>
        #             """
        #     maze_container.appendChild(win_message)

    def show_win_modal(self):
        """Show win modal overlay similar to custom maze player"""
        # Remove any existing win message first
        existing_message = document.querySelector(".win-message")
        if existing_message:
            existing_message.remove()

        # Determine next level info
        next_level = self.level + 1
        is_final_level = self.level >= 10

        # Create overlay div for better visibility
        win_overlay = document.createElement("div")
        win_overlay.className = "win-message fixed inset-0 bg-black/50 flex items-center justify-center z-50"

        if is_final_level:
            win_overlay.innerHTML = f"""
                <div class="bg-green-500/20 backdrop-blur-sm rounded-xl p-6 max-w-md mx-auto border border-green-400/30 relative">
                <button class="absolute top-3 right-3 text-slate-300 hover:text-white text-xl" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
                <div class="text-center">
                    <i class="fas fa-crown text-4xl text-yellow-400 mb-3"></i>
                    <h3 class="text-2xl font-bold text-green-400 mb-2">Congratulations!</h3>
                    <p class="text-slate-200">You completed ALL levels!</p>
                    <p class="text-slate-300">Final level completed in {self.moves} moves.</p>
                    <p class="text-slate-300 mt-2">You are a Maze Master!</p>
                </div>
                </div>
            """
        else:
            win_overlay.innerHTML = f"""
                <div class="bg-green-500/20 backdrop-blur-sm rounded-xl p-6 max-w-md mx-auto border border-green-400/30 relative">
                <button class="absolute top-3 right-3 text-slate-300 hover:text-white text-xl" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
                <div class="text-center">
                    <i class="fas fa-trophy text-4xl text-yellow-400 mb-3"></i>
                    <h3 class="text-2xl font-bold text-green-400 mb-2">Level {self.level} Completed!</h3>
                    <p class="text-slate-200">You reached the exit in {self.moves} moves.</p>
                    <p class="text-slate-300 mt-2">Ready for Level {next_level}?</p>
                </div>
                </div>
            """

        # Add to body for better overlay effect
        document.body.appendChild(win_overlay)

        # Show toast notification as well
        if is_final_level:
            self.show_toast(
                "🎉 All levels completed! You're a Maze Master!", "success")
        else:
            self.show_toast(
                f"🏆 Level {self.level} completed in {self.moves} moves!", "success")

    def show_toast(self, message, type="success"):
        """Show toast notification"""
        # Create toast container if it doesn't exist
        toast_container = document.getElementById('toast-container')
        if not toast_container:
            toast_container = document.createElement('div')
            toast_container.id = 'toast-container'
            toast_container.className = 'fixed top-4 right-4 z-50'
            document.body.appendChild(toast_container)

        toast = document.createElement('div')
        toast.className = f'toast {type} mb-2'
        toast.innerHTML = f"""
            <div class="flex items-center">
                <i class="fas fa-{type == 'success' and 'check-circle' or 'exclamation-circle'} mr-3"></i>
                <span>{message}</span>
            </div>
        """
        toast_container.appendChild(toast)

        # Show toast
        setTimeout(create_proxy(lambda: toast.classList.add('show')), 10)

        # Remove toast after delay
        setTimeout(create_proxy(lambda:
                                toast.classList.remove('show') and
                                setTimeout(create_proxy(
                                    lambda: toast.remove() if toast.parentNode else None), 300)
                                ), 4000)


# Initialize the game when the page loads
game = MazeGame()
