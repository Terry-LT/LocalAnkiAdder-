# 📚 Anki Vocabulary Importer

A simple Python GUI tool that helps you bulk‑import vocabulary into **Anki** using the [AnkiConnect](https://ankiweb.net/shared/info/2055492159) add‑on.

> **Vibe coding moment** – I created this because I got tired of copy‑pasting vocabulary one by one. Now I paste hundreds of words in seconds and let the script do the work. Perfect for language learners!

---

## ✨ Features

- ✅ **Create Anki decks** directly from the GUI  
- ✅ **Bulk import vocabulary** – paste or type entries in a simple format  
- ✅ **Automatic parsing** – entries separated by `;` or newlines, split on `=`  
- ✅ **Smart error handling** – skips duplicates, continues with valid entries  
- ✅ **Automatic note type setup** – creates the `Basic` note type if missing  
- ✅ **Clear status messages** – tells you exactly what’s happening  

---

## 📋 Prerequisites

- [Anki](https://apps.ankiweb.net/) (desktop version) **running** with the **AnkiConnect** add‑on installed (add‑on code `2055492159`)
- Internet connection is **not** required – everything works locally.

---

## 🔧 Installation

1. **Clone or download** this repository (or just save the script as `main.py`).

2. **Install dependencies** (requests and tkinter – tkinter is usually built‑in):
   ```bash
   pip install requests
   ```
   (On Linux you might need `python3-tk` – e.g., `sudo apt install python3-tk`)

3. **Make sure Anki is running** and AnkiConnect is enabled.

---

## 🚀 Usage

1. **Run the script**:
   ```bash
   python main.py
   ```

2. **In the GUI**:
   - Enter a **deck name** (e.g., `German Vocabulary`).
   - Click **Create Deck** – you’ll see a success message.
   - In the large text area, paste your vocabulary in this format:
     ```
     bleiben = to stay / to remain; umziehen = to move (change residence);
     laufen = to run
     essen = to eat
     ```
     - Entries can be separated by **semicolons** (`;`) or **newlines**.
     - Each entry must contain an **equals sign** (`=`) – the part before becomes the **Front**, the part after becomes the **Back**.
     - Spaces around the `=` are ignored.
   - Click **Add Notes** – the script parses everything and adds the notes to the specified deck.
   - Check the **status area** for results and any errors (e.g., duplicates).

3. **Open Anki** – the deck and notes should appear instantly.

---

## 🛠 Troubleshooting

| Problem | Solution |
|--------|----------|
| **"AnkiConnect is not reachable"** | Make sure Anki is open, and AnkiConnect is installed and enabled (Tools → Add‑ons). Restart Anki if needed. |
| **"model was not found: Basic"** | The script now creates it automatically – no action needed. |
| **Notes are not added** | Check the status area – duplicates or malformed entries are reported. |
| **"WinError 10061"** | AnkiConnect is not listening. Ensure Anki is running and the port `8765` is not blocked by a firewall. |
| **No module named 'requests'** | Install it: `pip install requests` |

---

## 📝 Notes

- The script uses the **Basic** note type with fields `Front` and `Back`.  
- **Duplicates** are skipped (the script prevents adding the same note twice in the same deck).  
- All communication is **local** – no data is sent anywhere.  
- If you want a different note type, you can modify the `modelName` and fields in the script.
