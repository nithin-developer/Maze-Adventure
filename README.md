# 🎮 Maze Adventure

**A sophisticated web-based maze game featuring procedural generation, custom maze creation, and interactive gameplay**

[![Python](https://img.shields.io/badge/Python-PyScript-blue.svg)](https://pyscript.net/)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat&logo=html5&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat&logo=css3&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/CSS)
[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=flat&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)

## 🚀 Features

### 🎯 Random Maze Generation
- **Algorithm**: Randomized Depth-First Search (DFS) for optimal maze generation
- **Progressive Difficulty**: Maze size increases with each level (8x8 to 15x15)
- **Perfect Mazes**: Every cell is reachable with exactly one path between any two points

### 🛠️ Custom Maze Creator
- **Interactive Builder**: Paint walls, paths, start/end points with intuitive tools
- **Multiple Sizes**: Create mazes from 8x8 to 15x15 grids
- **Persistent Storage**: Save and load custom mazes using IndexedDB
- **Validation System**: Automatic path validation to ensure solvable mazes

### 🎵 Immersive Audio Experience
- **Synthetic Sound Effects**: Web Audio API-powered sounds for all interactions
- **Dynamic Feedback**: Different tones for movement, wins, errors, and achievements
- **No External Assets**: All audio generated procedurally for consistent experience

### 📱 Modern UI/UX
- **Responsive Design**: Optimized for desktop and mobile devices
- **Dark Theme**: Modern dark interface with gradient backgrounds
- **Visual Feedback**: Smooth animations and transitions
- **Accessibility**: Keyboard navigation support (WASD/Arrow keys)

## 🏗️ Technology Stack

### Frontend
- **PyScript 2025.7.3**: Python-in-browser runtime for game logic
- **HTML5**: Semantic markup and modern web standards
- **CSS3**: Advanced styling with gradients, animations, and transitions
- **Tailwind CSS**: Utility-first CSS framework for rapid UI development
- **Font Awesome 6**: Professional iconography

### Audio
- **Web Audio API**: Real-time audio synthesis and processing
- **Synthetic Oscillators**: Procedural sound generation without external files

### Data Storage
- **IndexedDB**: Client-side database for custom maze persistence
- **Local Storage**: Game statistics and preferences

### Algorithms
- **Depth-First Search (DFS)**: Core maze generation algorithm
- **Randomized Backtracking**: Ensures perfect maze properties
- **Path Validation**: A* pathfinding for maze solvability verification

## 📋 Setup Instructions

### Prerequisites
- Modern web browser with JavaScript enabled
- Web server (for local development) or static hosting

### Quick Start

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd Maze
   ```

2. **Local Development Server**
   
   **Option A: Python HTTP Server**
   ```bash
   # Python 3
   python -m http.server 8000
   
   # Python 2
   python -m SimpleHTTPServer 8000
   ```
   
   **Option B: Node.js HTTP Server**
   ```bash
   npx http-server . -p 8000
   ```
   
   **Option C: PHP Development Server**
   ```bash
   php -S localhost:8000
   ```

3. **Access the Application**
   Open your browser and navigate to:
   - Random Maze Game: `http://localhost:8000/index.html`
   - Maze Creator: `http://localhost:8000/custom_maze.html`
   - Custom Maze Player: `http://localhost:8000/play_custom_maze.html`




## 🎮 How to Play

### Random Maze Game
1. **Objective**: Navigate from the top-left corner to the bottom-right exit
2. **Controls**: 
   - **Keyboard**: WASD or Arrow keys
   - **Mouse**: Click directional buttons
3. **Progression**: Complete levels to unlock larger, more challenging mazes
4. **Scoring**: Minimize moves for better performance

### Custom Maze Creator
1. **Select Tool**: Choose between Path, Wall, Start, or End tools
2. **Set Size**: Pick maze dimensions (8x8 to 15x15)
3. **Paint Maze**: Click and drag to place elements
4. **Save**: Give your maze a name and save for later
5. **Share**: Custom mazes are stored locally and can be played anytime

## 🧠 Algorithm Deep Dive

### Randomized Depth-First Search (DFS)

Our maze generation uses a sophisticated implementation of randomized DFS:

```python
def _generate_paths(self, row, col):
    # Mark current cell as path
    self.maze[row][col] = 'path'
    
    # Define possible directions (right, down, left, up)
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    random.shuffle(directions)  # Randomization key to algorithm
    
    for dr, dc in directions:
        new_row, new_col = row + dr * 2, col + dc * 2
        
        if 0 <= new_row < self.maze_size and 0 <= new_col < self.maze_size:
            if self.maze[new_row][new_col] == 'wall':
                # Carve path to new cell
                self.maze[row + dr][col + dc] = 'path'
                self._generate_paths(new_row, new_col)
```

**Why DFS for Maze Generation?**
- **Perfect Mazes**: Creates exactly one path between any two points
- **Natural Branching**: Produces realistic, challenging maze structures
- **Guaranteed Solvability**: Every generated maze has a solution
- **Efficient**: O(n) time complexity for n cells
- **Memory Efficient**: Uses recursion stack, minimal additional memory

## 📁 Project Structure

```
Maze/
├── 📄 index.html              # Random maze game
├── 📄 custom_maze.html        # Maze creation interface
├── 📄 play_custom_maze.html   # Custom maze player
├── 📄 sound_test.html         # Audio system testing
├── 📄 maze.html               # Legacy maze interface
├── 📁 assets/
│   └── 📄 style.css           # Global styles and animations
├── 📁 scripts/
│   ├── 📄 main.py             # Random maze game logic
│   ├── 📄 custom_maze.py      # Maze creator functionality
│   └── 📄 play_custom_maze.py # Custom maze player logic
└── 📄 README.md               # This file
```

## 🎨 Audio System

### Sound Categories
- **Movement**: Pleasant 880Hz sine wave (A5 note)
- **Victory**: Ascending chord progression (C5, E5, G5, C6)
- **Wall Hit**: 150Hz sawtooth wave for feedback
- **Level Up**: Musical scale for achievement
- **Save/Success**: Triumphant chord sequence
- **Error**: Low-frequency buzz for invalid actions

### Implementation
```javascript
// Example: Victory sound generation
const frequencies = [523, 659, 784, 1047];  // C5, E5, G5, C6
frequencies.forEach((freq, i) => {
    const osc = audioContext.createOscillator();
    const gain = audioContext.createGain();
    // ... audio processing
});
```

## 🛠️ Development

### File Organization
- **HTML Files**: User interfaces and PyScript integration
- **Python Scripts**: Game logic, maze generation, and data management
- **CSS Assets**: Styling, animations, and responsive design
- **No Build Process**: Direct execution in browser via PyScript

### Adding New Features
1. **New Game Mode**: Create new HTML file and corresponding Python script
2. **Enhanced Audio**: Modify `play_sound()` methods in Python classes
3. **UI Improvements**: Update CSS classes and HTML structure
4. **Algorithm Changes**: Modify `_generate_paths()` in `main.py`

### Performance Considerations
- **PyScript Loading**: Initial load includes Python runtime (~2-3 seconds)
- **Memory Usage**: Mazes cached in browser memory for fast access
- **Audio Latency**: Web Audio API provides real-time sound synthesis
- **Storage Limits**: IndexedDB supports large custom maze collections

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🏆 Credits

- **Algorithm**: Classic maze generation techniques adapted for web
- **Audio**: Web Audio API implementation for synthetic sounds
- **UI Framework**: Tailwind CSS for modern, responsive design
- **Python Runtime**: PyScript for Python-in-browser execution
- **Icons**: Font Awesome for professional iconography

## 🎯 Future Enhancements

- [ ] **Multiplayer Mode**: Real-time competitive maze solving
- [ ] **AI Solver**: Watch AI algorithms solve mazes
- [ ] **Maze Themes**: Visual themes and texture packs
- [ ] **Mobile App**: Native mobile application
- [ ] **Advanced Algorithms**: Implement Kruskal's, Prim's, and Wilson's algorithms
- [ ] **3D Mazes**: Three-dimensional maze exploration
- [ ] **Social Features**: Share mazes and compete with friends

---

**Built with ❤️ using Python, PyScript, and modern web technologies**

*Ready to get lost in the maze? Start your adventure now!* 🎮✨
