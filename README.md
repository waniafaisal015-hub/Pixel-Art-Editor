# 🎨 Pixel Art Editor

**Pixel Art Editor** is a desktop pixel art, typography, and digital coloring book studio built with a **C++ Data Structures & Algorithms (DSA) backend** and a **Python GUI** (Tkinter & Pillow). Designed with a sleek dark ribbon interface inspired by MS Paint, it combines high-speed raster rendering with multi-layer workflows, frame-by-frame animation, custom typography, and an animated AI drawing brush.

---

## ✨ Key Features

- **⚡ Zero-Lag Raster Engine:** Smooth, responsive drawing powered by cached PIL image buffers and localized region updates (`update_region_fast`).
- **🖌️ Complete Toolset & Symmetry:** Pencil, Fill Bucket, Eraser, Color Picker, Selection box, 9 geometric shapes (filled or outlined), and real-time horizontal/vertical symmetry.
- **📚 Multi-Layer Architecture:** Add, toggle visibility, lock, delete, and merge layers—perfect for separating line art from color fills.
- **🎞️ Frame Timeline & Export:** Create, duplicate, preview, and export frame-by-frame animations as **Animated GIFs**, or save crisp **PNGs** and print-ready coloring sheets.
- **🔤 Custom Typography & Sticker Picker:** Stamp custom text with selectable font families, sizes, and bold styling, or pick from a visual library of scalable pixel sprites.
- **📖 Illustrated Coloring Book & Animated AI Brush:** Load detailed vector-rendered coloring book scenes (with locked line art layers) or generate custom art via AI Studio—complete with a live animated brush cursor that reveals artwork stroke by stroke.

---

## 🧠 C++ & DSA Architecture

The core engine applies fundamental **Data Structures and Algorithms** for performance and state management:

| Data Structure / Algorithm | Application in Pixel Studio |
| :--- | :--- |
| **Stacks (`std::stack`)** | Multi-step **Undo / Redo** state history snapshots |
| **Queues (`std::queue`) & BFS** | **Flood-Fill Bucket** region traversal and **Animated AI Brush** stroke playback |
| **Vectors & 2D Arrays (`std::vector`)** | Dynamic pixel raster grids, multi-layer compositing, and animation frame storage |
| **Bresenham's Line & Polygon Algorithms** | Crisp pixel-accurate line, shape, and boundary rasterization |

---

## 🛠️ Tech Stack

- **Backend / Core Logic:** C++ (Data Structures & Algorithms)
- **Frontend GUI & Imaging:** Python 3, `tkinter`, `Pillow (PIL)`
- **AI Integration:** Local LLM support via Ollama & generative image APIs

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.8+**
- **Pillow** library:
  ```bash
  pip install pillow
  ```

### Running the Application
1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/pixel-studio-ultimate-dark.git
   cd pixel-studio-ultimate-dark
   ```
2. Launch the studio:
   ```bash
   python pixel_studio_ultimate_dark.py
   ```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action | Shortcut | Action |
| :--- | :--- | :--- | :--- |
| `Ctrl + N` | New Canvas | `B` | Pencil Tool |
| `Ctrl + S` | Save PNG | `F` | Fill Bucket |
| `Ctrl + Z` | Undo | `E` | Eraser |
| `Ctrl + Y` | Redo | `I` | Color Picker |
| `Esc` | Clear Selection | `X` | Text Tool |

---

## 👥 Team & Contributors

Developed collaboratively by:
- **Project Lead & Developer**
- **Fatima**
- **Zuha**
