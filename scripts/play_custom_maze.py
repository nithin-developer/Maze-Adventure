import uuid
import asyncio
from datetime import datetime
from js import document, console, window, location, indexedDB, setTimeout, Audio
from pyodide.ffi import create_proxy


class CustomMazePlayer:
    def __init__(self):
        # Game state
        self.maze_id = None
        self.maze_name = "Custom Maze"
        self.maze_size = 0
        self.maze_created = "Unknown"
        self.player_pos = [0, 0]
        self.start_pos = [0, 0]
        self.exit_pos = [0, 0]
        self.maze_grid = []
        self.moves = 0
        self.best_moves = 0
        self.game_over = False

        # Initialize sounds
        self.init_sounds()

        # Hide preloader first
        self.hide_preloader()

        # Get maze ID from URL
        self.get_maze_id_from_url()

        # Set up event listeners
        self.setup_event_listeners()

        # Load maze data
        asyncio.ensure_future(self.load_maze_data())

    def hide_preloader(self):
        """Hide the preloader when PyScript is ready"""
        document.body.classList.add('pyscript-ready')

    def init_sounds(self):
        """Initialize sound effects"""
        try:
            AudioContext = window.AudioContext or window.webkitAudioContext
            self.audio_context = AudioContext.new()
            self.sounds_enabled = True
            console.log("Audio initialized for custom maze player")
        except Exception as e:
            console.log(f"Audio initialization failed: {e}")
            self.sounds_enabled = False

    def play_sound(self, sound_type):
        """Play sound effect"""
        if not self.sounds_enabled or not hasattr(self, 'audio_context'):
            return
            
        try:
            oscillator = self.audio_context.createOscillator()
            gain_node = self.audio_context.createGain()
            oscillator.connect(gain_node)
            gain_node.connect(self.audio_context.destination)
            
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

    def get_maze_id_from_url(self):
        url_params = location.search[1:].split('&')
        for param in url_params:
            if param.startswith('maze_id='):
                self.maze_id = param.split('=')[1]
                break

        if not self.maze_id:
            self.show_toast("Maze ID not found in URL", "error")
            console.error("Maze ID not found in URL")

    def setup_event_listeners(self):
        # Movement buttons
        document.getElementById(
            "up-btn").addEventListener("click", create_proxy(lambda e: self.move_player('up')))
        document.getElementById("down-btn").addEventListener("click",
                                                             create_proxy(lambda e: self.move_player('down')))
        document.getElementById("left-btn").addEventListener("click",
                                                             create_proxy(lambda e: self.move_player('left')))
        document.getElementById("right-btn").addEventListener("click",
                                                              create_proxy(lambda e: self.move_player('right')))

        # Game buttons
        document.getElementById(
            "play-again-btn").addEventListener("click", create_proxy(self.reset_game))
        document.getElementById("new-maze-btn").addEventListener(
            "click", create_proxy(lambda e: setattr(location, 'href', "custom_maze.html")))

        # Keyboard controls
        window.addEventListener("keydown", create_proxy(self.handle_keydown))

    async def load_maze_data(self):
        if not self.maze_id:
            return

        # Show loading overlay
        document.getElementById("loading-overlay").style.display = "flex"

        try:
            # Open database
            request = indexedDB.open("MazeDB", 1)

            # Handle database open success
            @create_proxy
            def on_success(event):
                db = event.target.result

                # Get the maze data
                transaction = db.transaction(["mazes"], "readonly")
                store = transaction.objectStore("mazes")
                request = store.get(self.maze_id)

                @create_proxy
                def on_get_success(event):
                    maze_data = event.target.result
                    if maze_data:
                        self.maze_name = maze_data.name
                        self.maze_size = maze_data.size
                        self.maze_created = datetime.fromisoformat(
                            maze_data.created_at).strftime("%b %d, %Y")
                        self.player_pos = [
                            maze_data.start_pos.row, maze_data.start_pos.col]
                        self.exit_pos = [
                            maze_data.end_pos.row, maze_data.end_pos.col]
                        self.maze_grid = maze_data.grid

                        # Update UI
                        document.getElementById(
                            "maze-name").textContent = self.maze_name
                        document.getElementById(
                            "maze-size").textContent = f"{self.maze_size}x{self.maze_size}"
                        document.getElementById(
                            "maze-created").textContent = self.maze_created

                        # Render the maze
                        self.render_maze()

                        # Hide loading overlay
                        document.getElementById(
                            "loading-overlay").style.display = "none"
                    else:
                        self.show_toast("Maze not found", "error")
                        document.getElementById(
                            "loading-overlay").style.display = "none"

                @create_proxy
                def on_get_error(event):
                    console.error("Error loading maze:", event.target.error)
                    self.show_toast("Error loading maze", "error")
                    document.getElementById(
                        "loading-overlay").style.display = "none"

                request.onsuccess = on_get_success
                request.onerror = on_get_error

            # Handle errors
            @create_proxy
            def on_error(event):
                console.error("Database error:", event.target.error)
                self.show_toast("Database error", "error")
                document.getElementById(
                    "loading-overlay").style.display = "none"

            request.onsuccess = on_success
            request.onerror = on_error
        except Exception as e:
            console.error(f"Error loading maze: {e}")
            self.show_toast("Error loading maze", "error")
            document.getElementById("loading-overlay").style.display = "none"

    def render_maze(self):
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
                    icon = document.createElement("i")
                    icon.className = "fas fa-user text-xs text-white"
                    cell.appendChild(icon)
                elif [row, col] == self.exit_pos:
                    cell.classList.add("exit", "bg-red-500", "rounded-lg")
                    icon = document.createElement("i")
                    icon.className = "fas fa-flag text-xs text-white"
                    cell.appendChild(icon)
                elif self.maze_grid[row][col] == 'wall':
                    cell.classList.add("wall")
                else:
                    cell.classList.add("path")

                maze_container.appendChild(cell)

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
        if self.maze_grid[new_row][new_col] != 'wall':
            self.player_pos = [new_row, new_col]
            self.moves += 1
            
            # Play move sound
            self.play_sound("move")
            
            document.getElementById(
                "moves-display").textContent = str(self.moves)

            # Check for win condition
            if self.player_pos == self.exit_pos:
                self.game_over = True
                
                # Play win sound
                self.play_sound("win")
                
                self.handle_win()

            self.render_maze()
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

    def handle_win(self):
        # Update best moves if this is the best run
        if self.moves < self.best_moves or self.best_moves == 0:
            self.best_moves = self.moves
            # Check if element exists before updating
            best_moves_element = document.getElementById("best-moves")
            if best_moves_element:
                best_moves_element.textContent = str(self.best_moves)

        # Show win message with better positioning
        maze_container = document.getElementById("maze-container")
        
        # Remove any existing win message first
        existing_message = document.querySelector(".win-message")
        if existing_message:
            existing_message.remove()

        # Create overlay div for better visibility
        win_overlay = document.createElement("div")
        win_overlay.className = "win-message fixed inset-0 bg-black/50 flex items-center justify-center z-50"
        win_overlay.innerHTML = f"""
            <div class="bg-green-500/20 backdrop-blur-sm rounded-xl p-6 max-w-md mx-auto border border-green-400/30 relative">
            <button class="absolute top-3 right-3 text-slate-300 hover:text-white text-xl" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
            <div class="text-center">
                <i class="fas fa-trophy text-4xl text-yellow-400 mb-3"></i>
                <h3 class="text-2xl font-bold text-green-400 mb-2">Maze Completed!</h3>
                <p class="text-slate-200">You reached the exit in {self.moves} moves.</p>
                <p class="text-slate-300 mt-2">Press "Play Again" to restart.</p>
            </div>
            </div>
        """
        
        # Add to body instead of maze container for better overlay effect
        document.body.appendChild(win_overlay)
        
        # Show toast notification as well
        self.show_toast(f"Congratulations! Completed in {self.moves} moves!", "success")


    def reset_game(self, _=None):
        # Reset game state
        self.player_pos = self.start_pos.copy()
        self.moves = 0
        self.game_over = False

        # Update UI
        document.getElementById("moves-display").textContent = "0"
        self.render_maze()
        self.render_maze()

    def show_toast(self, message, type="success"):
        toast_container = document.getElementById('toast-container')
        toast = document.createElement('div')
        toast.className = f'toast {type}'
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
                                    lambda: toast.remove()), 300)
                                ), 3000)

# Initialize the game when PyScript is ready


def init_game():
    game = CustomMazePlayer()
    console.log("Custom Maze Player initialized")


# Start the game
init_game()
