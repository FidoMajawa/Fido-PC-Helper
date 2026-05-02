# Lisa PC Helper: Commands & Gestures

Welcome to **Lisa PC Helper**! This document outlines all the ways you can interact with your computer using hand gestures and voice commands.

## 🗣️ Voice Commands

To start issuing voice commands, you first need to get Lisa's attention using the wake word. Lisa will listen for your command for up to 10 seconds after hearing the wake word.

**Wake Word:** `"Hey Lisa"`

Once Lisa responds ("Yes?" / "Listening..."), you can use any of the following commands:

### 1. Opening Applications
*   `"open browser"` or `"open chrome"`
*   `"open notepad"`
*   `"open settings"`
*   `"open task manager"`
*   `"open command prompt"` or `"open terminal"`

### 2. Typing & Dictation
*   `"type [your text here]"`
    *   *Example:* `"type hello world"` will literally type "hello world" wherever your text cursor is currently active.
*   `"start dictation"`
    *   Lisa enters a continuous listening mode where *everything* you say is typed instantly, using highly accurate online speech recognition.
*   `"stop dictation"`
    *   Exits continuous dictation mode.

### 3. Window Controls
*   `"close window"` or `"close app"` - Closes the currently active window.
*   `"minimize"` - Minimizes the currently active window.
*   `"maximize"` - Maximizes the currently active window.
*   `"switch window"` or `"switch app"` - Simulates Alt+Tab to switch to the previous window.

### 4. Web Search
*   `"search for [your query]"`
    *   *Example:* `"search for weather in London"` will open your default browser and perform a Google search for that phrase.

### 5. Exit / Turn Off
*   `"stop listening"`
*   `"exit"`
*   `"turn off"`

---

## ✋ Hand Gestures

Lisa uses your webcam to track your hand. You can control the mouse cursor without touching your physical mouse.

### 1. Move Cursor
*   **Action:** Move your index finger around while keeping your hand open.
*   **Result:** The mouse cursor will follow the tip of your index finger across the screen. Lisa uses a smoothing algorithm to make the movement feel natural.

### 2. Left Click / Drag & Drop
*   **Action:** Pinch your **index finger tip** and **thumb tip** together.
*   **Result:** Performs a left mouse click at the current cursor position.
    *   *Note:* There is a 1-second delay (debounce) between clicks to prevent accidental rapid-clicking.
    *   **Drag & Drop:** If you *hold* the pinch for more than half a second and move your hand, Lisa will click and drag. Release the pinch to drop!

### 3. Double Click (Open File)
*   **Action:** Pinch your **middle finger tip** and **thumb tip** together.
*   **Result:** Performs a double left click, useful for opening files or folders.

### 4. Right Click
*   **Action:** Pinch your **ring finger tip** and **thumb tip** together.
*   **Result:** Performs a right mouse click (opens context menus).

### 5. Enter Key
*   **Action:** Pinch your **pinky finger tip** and **thumb tip** together.
*   **Result:** Simulates pressing the 'Enter' key on your keyboard.

### 6. Scroll Up / Down
*   **Action:** Extend your **index** and **middle** fingers together (like a peace sign) and move your hand up or down.
*   **Result:** Scrolls the active window in the direction of your movement.

### 7. Volume Control
*   **Action:** Pinch your **index**, **middle**, and **thumb** fingertips together and move your hand up or down.
*   **Result:** Moving up increases the PC volume; moving down decreases it.

---

> **Tip: Using Both Together:** You can use gestures to move your cursor to a text box, pinch to click inside it, and then say `"Hey Lisa, type Hello everyone"` to fill it out hands-free!
