#!/usr/bin/env python3
"""
Anki Vocabulary Importer with GUI - fixed createModel call.
"""

import tkinter as tk
from tkinter import scrolledtext
import requests
import json
import re

ANKI_CONNECT_URL = "http://127.0.0.1:8765"


def anki_request(action, **params):
    """Send a JSON-RPC request to AnkiConnect and return the parsed response."""
    payload = {"action": action, "version": 6, "params": params}
    try:
        resp = requests.post(ANKI_CONNECT_URL, json=payload, timeout=5)
        resp.raise_for_status()
        result = resp.json()
        if result.get("error") is not None:
            raise Exception(f"AnkiConnect error: {result['error']}")
        return result.get("result")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Network error: {e}")
    except json.JSONDecodeError:
        raise Exception("Invalid response from AnkiConnect")


def check_anki_connect():
    """Return True if AnkiConnect is reachable."""
    try:
        anki_request("version")
        return True
    except Exception:
        return False


def get_model_names():
    """Return list of existing model (note type) names."""
    return anki_request("modelNames")


def create_basic_model():
    """
    Create a 'Basic' note type with Front and Back fields.
    Uses separate parameters as required by AnkiConnect.
    Returns True on success.
    """
    model_name = "Basic"
    in_order_fields = ["Front", "Back"]
    css = ""
    is_cloze = False
    card_templates = [
        {
            "Name": "Card 1",
            "Front": "{{Front}}",
            "Back": "{{Front}}<hr id=answer>{{Back}}"
        }
    ]
    try:
        result = anki_request(
            "createModel",
            modelName=model_name,
            inOrderFields=in_order_fields,
            css=css,
            isCloze=is_cloze,
            cardTemplates=card_templates
        )
        return True
    except Exception as e:
        # If the model already exists, treat as success.
        if "already exists" in str(e):
            return True
        raise e


def ensure_basic_model():
    """Ensure the 'Basic' model exists; create it if not."""
    models = get_model_names()
    if "Basic" in models:
        return True
    return create_basic_model()


def create_deck(deck_name):
    """Create a new deck."""
    if not deck_name.strip():
        raise ValueError("Deck name cannot be empty.")
    return anki_request("createDeck", deck=deck_name.strip())


def get_deck_names():
    """Return list of existing deck names."""
    return anki_request("deckNames")


def add_notes(deck_name, note_entries):
    """
    Add multiple notes to the given deck.
    Returns (success_count, errors_list).
    """
    if not deck_name.strip():
        raise ValueError("Deck name cannot be empty.")
    if not note_entries:
        return 0, ["No valid entries provided."]

    # Ensure Basic model exists
    ensure_basic_model()

    notes = []
    for front, back in note_entries:
        notes.append({
            "deckName": deck_name.strip(),
            "modelName": "Basic",
            "fields": {"Front": front, "Back": back},
            "options": {"allowDuplicate": False, "duplicateScope": "deck"},
            "tags": []
        })

    try:
        results = anki_request("addNotes", notes=notes)
    except Exception as e:
        return 0, [str(e)]

    success_count = 0
    errors = []
    for idx, note_id in enumerate(results):
        if note_id is None:
            front, back = note_entries[idx]
            errors.append(f"Failed to add: '{front}' -> '{back}' (possibly duplicate)")
        else:
            success_count += 1
    return success_count, errors


def parse_vocabulary(text):
    """Parse vocabulary text into list of (front, back) pairs."""
    raw_parts = re.split(r'[;\n]+', text)
    entries = []
    for part in raw_parts:
        part = part.strip()
        if not part or '=' not in part:
            continue
        front, back = part.split('=', 1)
        front = front.strip()
        back = back.strip()
        if front and back:
            entries.append((front, back))
    return entries


class AnkiImporterApp:
    def __init__(self, root):
        self.root = root
        root.title("Anki Vocabulary Importer")
        root.geometry("600x600")
        root.resizable(True, True)

        # Deck creation frame
        deck_frame = tk.Frame(root)
        deck_frame.pack(pady=5, fill=tk.X, padx=10)

        tk.Label(deck_frame, text="Deck name:").pack(side=tk.LEFT, padx=5)
        self.deck_entry = tk.Entry(deck_frame, width=30)
        self.deck_entry.pack(side=tk.LEFT, padx=5)
        self.create_deck_btn = tk.Button(deck_frame, text="Create Deck", command=self.create_deck)
        self.create_deck_btn.pack(side=tk.LEFT, padx=5)

        # Vocabulary text area
        tk.Label(root, text="Vocabulary (format: front = back; entries separated by ; or newline):").pack(anchor=tk.W, padx=10, pady=5)
        self.vocab_text = scrolledtext.ScrolledText(root, height=15, wrap=tk.WORD)
        self.vocab_text.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        self.add_notes_btn = tk.Button(root, text="Add Notes", command=self.add_notes)
        self.add_notes_btn.pack(pady=5)

        tk.Label(root, text="Status:").pack(anchor=tk.W, padx=10)
        self.status_text = scrolledtext.ScrolledText(root, height=8, wrap=tk.WORD, state=tk.DISABLED)
        self.status_text.pack(padx=10, pady=5, fill=tk.X)

        # Initial connectivity check
        self.update_status("Checking AnkiConnect...")
        if check_anki_connect():
            self.update_status("AnkiConnect is reachable.")
            # Ensure Basic model exists
            try:
                ensure_basic_model()
                self.update_status("Basic note type is ready.")
            except Exception as e:
                self.update_status(f"WARNING: Could not ensure Basic model: {e}")
        else:
            self.update_status("ERROR: AnkiConnect not reachable. Make sure Anki is running with AnkiConnect installed.")

    def update_status(self, message, clear=False):
        self.status_text.config(state=tk.NORMAL)
        if clear:
            self.status_text.delete(1.0, tk.END)
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)

    def create_deck(self):
        deck_name = self.deck_entry.get().strip()
        if not deck_name:
            self.update_status("ERROR: Deck name cannot be empty.")
            return
        if not check_anki_connect():
            self.update_status("ERROR: AnkiConnect not reachable.")
            return
        try:
            result = create_deck(deck_name)
            self.update_status(f"Deck '{deck_name}' created successfully (ID: {result}).")
        except Exception as e:
            self.update_status(f"ERROR creating deck: {e}")

    def add_notes(self):
        deck_name = self.deck_entry.get().strip()
        if not deck_name:
            self.update_status("ERROR: Deck name cannot be empty.")
            return
        if not check_anki_connect():
            self.update_status("ERROR: AnkiConnect not reachable.")
            return

        vocab_text = self.vocab_text.get(1.0, tk.END)
        entries = parse_vocabulary(vocab_text)
        if not entries:
            self.update_status("No valid vocabulary entries found. Please check format.")
            return

        # Ensure Basic model exists before adding
        try:
            ensure_basic_model()
        except Exception as e:
            self.update_status(f"ERROR: Could not create Basic note type: {e}")
            return

        self.update_status(f"Adding {len(entries)} notes to deck '{deck_name}'...")
        success_count, errors = add_notes(deck_name, entries)

        if success_count > 0:
            self.update_status(f"Successfully added {success_count} note(s).")
        if errors:
            for err in errors:
                self.update_status(f"Error: {err}")
        if not success_count and not errors:
            self.update_status("No notes were added (no errors reported).")


def main():
    root = tk.Tk()
    app = AnkiImporterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()