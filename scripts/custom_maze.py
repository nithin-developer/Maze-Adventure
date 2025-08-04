import random
import uuid
import asyncio
from datetime import datetime
from js import document, console, window, Object, indexedDB, confirm, setTimeout, Element, Audio
from pyodide.ffi import create_proxy, to_js


class CustomMazeCreator:
    def __init__(self):
        # Game state
        self.current_tool = 'path'
        self.current_size = 8
        self.start_pos = {'row': 0, 'col': 0}
        self.end_pos = {'row': 8, 'col': 8}
        self.grid = []
        self.drawing = False
        self.db = None

        # Initialize sounds
        self.init_sounds()

        # Hide preloader first
        self.hide_preloader()

        # Database setup
        self.setup_database()

        # Initialize the grid
        self.initialize_grid(self.current_size)

        # Set up event listeners
        self.setup_event_listeners()

        # Load saved mazes
        asyncio.ensure_future(self.load_mazes())

    def hide_preloader(self):
        """Hide the preloader when PyScript is ready"""
        document.body.classList.add('pyscript-ready')

    def init_sounds(self):
        """Initialize sound effects"""
        try:
            AudioContext = window.AudioContext or window.webkitAudioContext
            self.audio_context = AudioContext.new()
            self.sounds_enabled = True
            console.log("Audio initialized for maze creator")
        except Exception as e:
            console.log(f"Audio initialization failed: {e}")
            self.sounds_enabled = False

    def play_sound(self, sound_type):
        """Play sound effect for maze creation actions"""
        if not self.sounds_enabled or not hasattr(self, 'audio_context'):
            return
            
        try:
            oscillator = self.audio_context.createOscillator()
            gain_node = self.audio_context.createGain()
            oscillator.connect(gain_node)
            gain_node.connect(self.audio_context.destination)
            
            current_time = self.audio_context.currentTime
            
            if sound_type == "move":
                # Pleasant bell-like sound for movement/interactions
                oscillator.frequency.setValueAtTime(880, current_time)  # A5 note
                oscillator.type = "sine"
                gain_node.gain.setValueAtTime(0.3, current_time)
                gain_node.gain.exponentialRampToValueAtTime(0.01, current_time + 0.2)
                oscillator.start(current_time)
                oscillator.stop(current_time + 0.2)
                
            elif sound_type == "click":
                # Click sound for cell placement
                oscillator.frequency.setValueAtTime(1200, current_time)
                oscillator.type = "square"
                gain_node.gain.setValueAtTime(0.25, current_time)
                gain_node.gain.exponentialRampToValueAtTime(0.01, current_time + 0.1)
                oscillator.start(current_time)
                oscillator.stop(current_time + 0.1)
                
            elif sound_type == "save":
                # Success sound for saving maze - triumphant chord
                frequencies = [523, 659, 784]  # C5, E5, G5
                for i, freq in enumerate(frequencies):
                    osc = self.audio_context.createOscillator()
                    gain = self.audio_context.createGain()
                    osc.connect(gain)
                    gain.connect(self.audio_context.destination)
                    
                    start_time = current_time + (i * 0.1)
                    osc.frequency.setValueAtTime(freq, start_time)
                    osc.type = "sine"
                    gain.gain.setValueAtTime(0.4, start_time)
                    gain.gain.exponentialRampToValueAtTime(0.01, start_time + 0.3)
                    osc.start(start_time)
                    osc.stop(start_time + 0.3)
                    
            elif sound_type == "error":
                # Error sound - low buzzer
                oscillator.frequency.setValueAtTime(150, current_time)
                oscillator.type = "sawtooth"
                gain_node.gain.setValueAtTime(0.3, current_time)
                gain_node.gain.exponentialRampToValueAtTime(0.01, current_time + 0.4)
                oscillator.start(current_time)
                oscillator.stop(current_time + 0.4)
                
        except Exception as e:
            console.log(f"Sound playback error: {e}")

    def setup_database(self):
        # Open or create the database
        request = indexedDB.open("MazeDB", 1)

        # Create object store if needed
        @create_proxy
        def on_upgrade_needed(event):
            db = event.target.result
            if not db.objectStoreNames.contains("mazes"):
                store = db.createObjectStore("mazes", {"keyPath": "id"})
                store.createIndex("name", "name", {"unique": False})
                console.log("Database created")

        # Handle database open success
        @create_proxy
        def on_success(event):
            self.db = event.target.result
            console.log("Database opened successfully")

        # Handle errors
        @create_proxy
        def on_error(event):
            console.error("Database error:", event.target.error)

        request.onupgradeneeded = on_upgrade_needed
        request.onsuccess = on_success
        request.onerror = on_error

    def setup_event_listeners(self):
        # Tab switching
        for tab in document.querySelectorAll('.nav-tab'):
            tab.addEventListener('click', create_proxy(self.switch_tab))

        # Tool selection
        for btn in document.querySelectorAll('.tool-btn'):
            btn.addEventListener('click', create_proxy(self.set_tool))

        # Dimension selection
        for card in document.querySelectorAll('.dimension-card'):
            card.addEventListener(
                'click', create_proxy(self.select_dimension))

        # Buttons
        document.getElementById(
            'save-maze-btn').addEventListener('click', create_proxy(self.save_maze))
        document.getElementById(
            'clear-btn').addEventListener('click', create_proxy(self.clear_walls))
        document.getElementById(
            'validate-btn').addEventListener('click', create_proxy(self.validate_path))

    def switch_tab(self, event):
        tab = event.target
        tab_id = tab.getAttribute('data-tab')

        # Update active tab
        for t in document.querySelectorAll('.nav-tab'):
            t.classList.remove('active')
        tab.classList.add('active')

        # Show active content
        for content in document.querySelectorAll('.tab-content'):
            content.classList.remove('active')
        document.getElementById(tab_id).classList.add('active')

        self.play_sound('move')

        # Load mazes when switching to browse tab
        if tab_id == 'browse-tab':
            asyncio.ensure_future(self.load_mazes())

    def set_tool(self, event):
        btn = event.target.closest('.tool-btn')
        if not btn:
            return

        # Update active tool
        for b in document.querySelectorAll('.tool-btn'):
            b.classList.remove('active')
        btn.classList.add('active')

        self.current_tool = btn.getAttribute('data-tool')
        self.play_sound('move')
        console.log(f"Tool set to: {self.current_tool}")

    def select_dimension(self, event):
        card = event.target.closest('.dimension-card')
        if not card:
            return

        # Update active dimension
        for c in document.querySelectorAll('.dimension-card'):
            c.classList.remove('selected')
        card.classList.add('selected')

        size = int(card.getAttribute('data-size'))
        self.play_sound('move')
        self.initialize_grid(size)

    def initialize_grid(self, size):
        self.current_size = size
        self.start_pos = {'row': 0, 'col': 0}
        self.end_pos = {'row': size-1, 'col': size-1}
        self.grid = []

        # Create grid structure
        for i in range(size):
            row = []
            for j in range(size):
                # Default to path
                row.append('path')
            self.grid.append(row)

        # Render grid
        self.render_grid()

    def render_grid(self):
        maze_grid = document.getElementById('maze-grid')
        maze_grid.innerHTML = ''
        size = self.current_size

        # Set grid columns
        maze_grid.style.gridTemplateColumns = f'repeat({size}, minmax(0, 1fr))'

        # Create grid cells
        for i in range(size):
            for j in range(size):
                cell = document.createElement('div')
                cell.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded'
                cell.dataset.row = str(i)
                cell.dataset.col = str(j)

                # Set cell type
                if i == self.start_pos['row'] and j == self.start_pos['col']:
                    cell.dataset.type = 'start'
                    cell.classList.add(
                        'player', 'bg-green-500', 'rounded-full')
                    icon = document.createElement('i')
                    icon.className = 'fas fa-play text-white text-xs'
                    cell.appendChild(icon)
                elif i == self.end_pos['row'] and j == self.end_pos['col']:
                    cell.dataset.type = 'end'
                    cell.classList.add('exit', 'bg-red-500', 'rounded-lg')
                    icon = document.createElement('i')
                    icon.className = 'fas fa-flag text-white text-xs'
                    cell.appendChild(icon)
                elif self.grid[i][j] == 'wall':
                    cell.dataset.type = 'wall'
                    cell.classList.add('wall')
                else:
                    cell.dataset.type = 'path'
                    cell.classList.add('path')

                # Event listeners
                cell.addEventListener('mousedown', create_proxy(
                    self.handle_cell_mouse_down))
                cell.addEventListener('mouseenter', create_proxy(
                    self.handle_cell_mouse_enter))
                cell.addEventListener(
                    'mouseup', create_proxy(self.handle_cell_mouse_up))

                maze_grid.appendChild(cell)

    def handle_cell_mouse_down(self, event):
        self.drawing = True
        cell = event.target.closest('.maze-cell')
        if cell:
            self.update_cell(cell)

    def handle_cell_mouse_enter(self, event):
        if self.drawing:
            cell = event.target.closest('.maze-cell')
            if cell:
                self.update_cell(cell)

    def handle_cell_mouse_up(self, event):
        self.drawing = False

    def update_cell(self, cell):
        row = int(cell.dataset.row)
        col = int(cell.dataset.col)
        current_type = cell.dataset.type

        # Don't allow modifying start/end positions with other tools
        if (current_type == 'start' or current_type == 'end') and \
           (self.current_tool != 'start' and self.current_tool != 'end'):
            return

        # Handle tool actions
        if self.current_tool == 'path':
            if current_type != 'start' and current_type != 'end':
                cell.dataset.type = 'path'
                cell.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded path'
                self.grid[row][col] = 'path'
                self.play_sound('move')
        elif self.current_tool == 'wall':
            if current_type != 'start' and current_type != 'end':
                cell.dataset.type = 'wall'
                cell.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded wall'
                self.grid[row][col] = 'wall'
                self.play_sound('move')
        elif self.current_tool == 'start':
            # Clear previous start
            prev_start = document.querySelector(
                '.maze-cell[data-type="start"]')
            if prev_start:
                prev_start.dataset.type = 'path'
                prev_start.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded path'
                self.grid[int(prev_start.dataset.row)][int(
                    prev_start.dataset.col)] = 'path'

            # Set new start
            cell.dataset.type = 'start'
            cell.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded player bg-green-500 rounded-full'
            icon = document.createElement('i')
            icon.className = 'fas fa-play text-white text-xs'
            cell.innerHTML = ''
            cell.appendChild(icon)

            self.start_pos = {'row': row, 'col': col}
            self.grid[row][col] = 'start'
            self.play_sound('move')
        elif self.current_tool == 'end':
            # Clear previous end
            prev_end = document.querySelector(
                '.maze-cell[data-type="end"]')
            if prev_end:
                prev_end.dataset.type = 'path'
                prev_end.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded path'
                self.grid[int(prev_end.dataset.row)][int(
                    prev_end.dataset.col)] = 'path'

            # Set new end
            cell.dataset.type = 'end'
            cell.className = 'maze-cell w-8 h-8 md:w-10 md:h-10 rounded exit bg-red-500 rounded-lg'
            icon = document.createElement('i')
            icon.className = 'fas fa-flag text-white text-xs'
            cell.innerHTML = ''
            cell.appendChild(icon)

            self.end_pos = {'row': row, 'col': col}
            self.grid[row][col] = 'end'
            self.play_sound('move')

    def clear_walls(self, event):
        size = self.current_size
        for i in range(size):
            for j in range(size):
                if self.grid[i][j] == 'wall':
                    self.grid[i][j] = 'path'
        self.render_grid()
        self.play_sound('move')
        self.show_toast("All walls cleared!")

    def validate_path(self, event):
        # This would be a pathfinding algorithm in a real implementation
        self.play_sound('move')
        self.show_toast("Path validation would check for a valid route")

    def set_drawing_mode(self, drawing):
        # This would enable/disable drawing mode
        if drawing:
            self.show_toast("Draw mode enabled")
        else:
            self.show_toast("Erase mode enabled")

    async def save_maze(self, event):
        maze_name = document.getElementById('maze-name').value
        maze_desc = document.getElementById('maze-desc').value

        if not maze_name:
            self.play_sound('error')
            self.show_toast("Please enter a maze name", "error")
            return

        # Create maze object with serializable data
        maze_id = str(uuid.uuid4())
        maze_data = {
            'id': maze_id,
            'name': maze_name,
            'description': maze_desc,
            'size': self.current_size,
            'start_pos': {'row': self.start_pos['row'], 'col': self.start_pos['col']},
            'end_pos': {'row': self.end_pos['row'], 'col': self.end_pos['col']},
            # Ensure it's a plain list
            'grid': [list(row) for row in self.grid],
            'created_at': datetime.now().isoformat()
        }

        # Save to IndexedDB
        transaction = self.db.transaction(["mazes"], "readwrite")
        store = transaction.objectStore("mazes")

        js_compatible_data = to_js(
            maze_data, dict_converter=Object.fromEntries)
        console.log("Saving maze:", js_compatible_data)
        # Use put instead of add and specify the key
        request = store.put(js_compatible_data, maze_id)

        # Handle success
        @create_proxy
        def on_success(event):
            self.play_sound('save')
            self.show_toast(f"Maze '{maze_name}' saved successfully!")
            # Switch to browse tab
            document.querySelector('[data-tab="browse-tab"]').click()

        # Handle error
        @create_proxy
        def on_error(event):
            console.error("Error saving maze:", event.target.error)
            self.play_sound('error')
            self.show_toast("Error saving maze!", "error")

        request.onsuccess = on_success
        request.onerror = on_error

    async def load_mazes(self):
        if not self.db:
            console.log("Database not ready yet")
            return

        transaction = self.db.transaction(["mazes"], "readonly")
        store = transaction.objectStore("mazes")
        request = store.getAll()

        # Handle success
        @create_proxy
        def on_success(event):
            mazes = event.target.result
            self.display_mazes(mazes)

        # Handle error
        @create_proxy
        def on_error(event):
            console.error("Error loading mazes:", event.target.error)
            self.play_sound('error')
            self.show_toast("Error loading mazes!", "error")

        request.onsuccess = on_success
        request.onerror = on_error

    def display_mazes(self, mazes):
        maze_list = document.getElementById('maze-list')
        no_mazes_message = document.getElementById('no-mazes-message')
        maze_list.innerHTML = ''

        if not mazes or len(mazes) == 0:
            no_mazes_message.style.display = 'block'
            return

        no_mazes_message.style.display = 'none'

        for maze in mazes:
            preview_cells = []

            # Convert JS object to Python dict
            if hasattr(maze, 'to_py'):
                maze = maze.to_py()

            for i in range(5):
                for j in range(5):
                    cell_class = self.get_preview_class(i, j, maze["size"])
                    start_icon = ""
                    end_icon = ""

                    if i == maze["start_pos"]["row"] and j == maze["start_pos"]["col"]:
                        start_icon = '<i class="fas fa-play text-green-500 text-xs"></i>'
                    if i == maze["end_pos"]["row"] and j == maze["end_pos"]["col"]:
                        end_icon = '<i class="fas fa-flag text-red-500 text-xs"></i>'

                    cell_html = f'<div class="maze-cell-preview {cell_class}">{start_icon}{end_icon}</div>'
                    preview_cells.append(cell_html)

            preview_html = ' '.join(preview_cells)

            # Format creation date
            created_date = datetime.fromisoformat(maze['created_at'])
            formatted_date = created_date.strftime("%b %d, %Y")

            # Create maze card
            maze_card = document.createElement('div')
            maze_card.className = 'maze-card rounded-xl p-5'
            maze_card.innerHTML = f"""
                        <div class="flex justify-between items-start mb-4">
                            <div>
                                <h4 class="text-lg font-bold text-slate-100">{maze['name']}</h4>
                                <div class="flex items-center gap-2 mt-1">
                                    <span class="text-xs bg-primary/20 text-primary px-2 py-1 rounded">{maze['size']}x{maze['size']}</span>
                                    <span class="text-xs bg-accent/20 text-accent px-2 py-1 rounded">{formatted_date}</span>
                                </div>
                            </div>
                        </div>

                        <div class="maze-preview mb-4">
                            <!-- Mini maze preview -->
                            {preview_html}
                        </div>

                        <div class="flex gap-2">
                            <button class="btn-glow bg-primary hover:bg-primary/90 text-white font-bold py-2 px-4 rounded-lg flex-1 play-btn" data-id="{maze['id']}">
                                Play Maze
                            </button>
                            <button class="btn-glow bg-slate-700 hover:bg-slate-600 text-white font-bold py-2 px-4 rounded-lg delete-btn" data-id="{maze['id']}">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    """
            maze_list.appendChild(maze_card)

        # Add event listeners to buttons
        for btn in document.querySelectorAll('.play-btn'):
            btn.addEventListener('click', create_proxy(self.play_maze))

        for btn in document.querySelectorAll('.edit-btn'):
            btn.addEventListener('click', create_proxy(self.edit_maze))

        for btn in document.querySelectorAll('.delete-btn'):
            btn.addEventListener('click', create_proxy(self.delete_maze))

    def get_preview_class(self, i, j, size):
        # Simplified preview logic
        if i == 0 and j == 0:
            return "path grid-highlight"
        elif i == 4 and j == 4:
            return "path"
        elif random.random() < 0.2:
            return "wall"
        return "path"

    def play_maze(self, event):
        maze_id = event.target.closest('.play-btn').getAttribute('data-id')
        self.play_sound('move')
        self.show_toast("Navigating to maze play page")
        window.location.href = f"play_custom_maze.html?maze_id={maze_id}"
        # In a real app: window.location.href = f"play_custom_maze.html?maze_id={maze_id}"

    def edit_maze(self, event):
        maze_id = event.target.closest('.edit-btn').getAttribute('data-id')
        self.show_toast(f"Editing maze: {maze_id}")
        # In a real app: load maze data into editor

    def delete_maze(self, event):
        maze_id = event.target.closest(
            '.delete-btn').getAttribute('data-id')
        maze_name = event.target.closest(
            '.maze-card').querySelector('h4').textContent

        if confirm(f"Are you sure you want to delete '{maze_name}'?"):
            transaction = self.db.transaction(["mazes"], "readwrite")
            store = transaction.objectStore("mazes")
            request = store.delete(maze_id)

            def closest_by_class(el, class_name):
                # Safely traverse up DOM tree until .maze-card is found
                while el and hasattr(el, "classList"):
                    if el.classList.contains(class_name):
                        return el
                    el = el.parentElement
                return None

            @create_proxy
            def on_success(event):
                self.play_sound('move')
                self.show_toast(f"Maze '{maze_name}' deleted!")

                # Use helper to find closest .maze-card safely
                maze_card = closest_by_class(event.target, 'maze-card')
                if maze_card:
                    maze_card.remove()

                # Show "no mazes" message if list is empty
                if document.querySelectorAll('.maze-card').length == 0:
                    document.getElementById(
                        'no-mazes-message').style.display = 'block'

            @create_proxy
            def on_error(event):
                console.error("Error deleting maze:", event.target.error)
                self.play_sound('error')
                self.show_toast("Error deleting maze!", "error")

            request.onsuccess = on_success
            request.onerror = on_error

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

# Initialize the app when PyScript is ready


def init_app():
    app = CustomMazeCreator()
    console.log("Custom Maze Creator initialized")


# Start the app
init_app()
