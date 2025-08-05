

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk
import sqlite3
import os

DB_FILE = "plants.db"

# --- Database Functions ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS plants (
            name TEXT PRIMARY KEY,
            watering TEXT,
            soil TEXT,
            fertilizer TEXT,
            weather TEXT,
            image TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            plant_name TEXT,
            note TEXT,
            FOREIGN KEY(plant_name) REFERENCES plants(name)
        )
    ''')
    # Insert sample data if not present
    for plant, data in PLANT_CARE.items():
        c.execute('SELECT name FROM plants WHERE name=?', (plant,))
        if not c.fetchone():
            c.execute('INSERT INTO plants VALUES (?, ?, ?, ?, ?, ?)', (
                plant, data['Watering'], data['Soil'], data['Fertilizer'], data['Weather'], data['Image']
            ))
    conn.commit()
    conn.close()

def get_plant_names():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT name FROM plants ORDER BY name')
    names = [row[0] for row in c.fetchall()]
    conn.close()
    return names

def get_plant_info(plant):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT watering, soil, fertilizer, weather, image FROM plants WHERE name=?', (plant,))
    row = c.fetchone()
    conn.close()
    if row:
        return {
            "Watering": row[0], "Soil": row[1], "Fertilizer": row[2],
            "Weather": row[3], "Image": row[4]
        }
    return None

def get_note(plant):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT note FROM notes WHERE plant_name=?', (plant,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else ""

def save_note_action():
    plant = plant_var.get()
    if not plant or plant == "Select a plant...":
        messagebox.showwarning("No Plant Selected", "Please select a plant before saving a note.")
        return
    note = text_note.get(1.0, tk.END).strip()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('DELETE FROM notes WHERE plant_name=?', (plant,))
    if note:
        c.execute('INSERT INTO notes VALUES (?, ?)', (plant, note))
    conn.commit()
    conn.close()
    label_status.config(text=f"Note for {plant} saved!", fg="#388E3C")

# --- UI Functions ---
def show_care_info(event=None):
    plant = plant_var.get()
    if not plant or plant == "Select a plant...":
        return

    care = get_plant_info(plant)
    if care:
        # Display care info
        info = (
            f"💧 Watering:\n  {care['Watering']}\n\n"
            f"🪴 Soil:\n  {care['Soil']}\n\n"
            f"🌱 Fertilizer:\n  {care['Fertilizer']}\n\n"
            f"☀️ Weather:\n  {care['Weather']}"
        )
        text_care.config(state='normal', fg="#333333")
        text_care.delete(1.0, tk.END)
        text_care.insert(tk.END, info)
        text_care.config(state='disabled')

        # Load and display image
        script_dir = os.path.dirname(os.path.abspath(__file__))
        img_path = os.path.join(script_dir, care.get("Image", ""))
        
        if care.get("Image") and os.path.exists(img_path):
            try:
                with Image.open(img_path) as img:
                    img = img.resize((200, 200), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    label_img.config(image=photo, text="", bg="#FFFFFF", width=200, height=200)
                    label_img.image = photo  # Keep a reference!
            except Exception as e:
                print(f"Error loading image {img_path}: {e}")
                label_img.config(image='', text="Image Load Error", font=("Helvetica", 12, "italic"), fg="#D32F2F", bg="#FFFFFF")
                label_img.image = None
        else:
            label_img.config(image='', text="No Image Available", font=("Helvetica", 12, "italic"), fg="#757575", bg="#FFFFFF")
            label_img.image = None
            
        # Load note
        text_note.delete(1.0, tk.END)
        text_note.insert(tk.END, get_note(plant))
        label_status.config(text="")
    else:
        # Clear fields if plant info not found
        text_care.config(state='normal')
        text_care.delete(1.0, tk.END)
        text_care.insert(tk.END, "Plant information not found.")
        text_care.config(state='disabled')
        label_img.config(image='', text="No Image Available", bg="#FFFFFF")
        label_img.image = None
        text_note.delete(1.0, tk.END)

# --- Sample Data ---
PLANT_CARE = {
    "Aloe Vera": {"Watering": "Every 2-3 weeks.", "Soil": "Well-draining, sandy.", "Fertilizer": "Monthly in spring/summer.", "Weather": "Bright, indirect sunlight.", "Image": "aloe_vera.png"},
    "Snake Plant": {"Watering": "Every 2-6 weeks.", "Soil": "Free-draining mix.", "Fertilizer": "Monthly in growing season.", "Weather": "Tolerates low light.", "Image": "snake_plant.png"},
    "Peace Lily": {"Watering": "Keep soil moist.", "Soil": "Rich, well-draining.", "Fertilizer": "Every 6 weeks in spring/summer.", "Weather": "Prefers filtered light.", "Image": "peace_lily.png"},
    "Spider Plant": {"Watering": "Water regularly.", "Soil": "Well-draining potting soil.", "Fertilizer": "Twice a month in growing season.", "Weather": "Bright, indirect light.", "Image": "spider_plant.png"},
    "Lavender": {"Watering": "Infrequently, let soil dry.", "Soil": "Well-drained, sandy.", "Fertilizer": "Minimal, compost in spring.", "Weather": "Loves full sun.", "Image": "lavender.png"},
    "Chamomile": {"Watering": "Regularly, keep moist.", "Soil": "Well-drained, sandy.", "Fertilizer": "Light feeding in spring.", "Weather": "Full sun to partial shade.", "Image": "chamomile.png"}
}

# --- UI Setup ---
# Initialize DB
init_db()

# Root window
root = tk.Tk()
root.title("🌿 GreenWorld Plant Care Companion 🌿")
root.geometry("800x650")
root.resizable(False, False)
root.configure(bg="#E8F5E9")

# Style
style = ttk.Style(root)
style.theme_use('clam')
style.configure("TCombobox",
                fieldbackground="#FFFFFF",
                background="#A5D6A7",
                foreground="#1B5E20",
                arrowcolor="#1B5E20",
                selectbackground="#66BB6A",
                selectforeground="#FFFFFF",
                padding=5)
style.map("TCombobox",
          fieldbackground=[('readonly', '#FFFFFF')],
          selectbackground=[('readonly', '#66BB6A')],
          selectforeground=[('readonly', '#FFFFFF')])

# Header
header_frame = tk.Frame(root, bg="#388E3C", pady=15)
header_frame.pack(fill=tk.X)
title = tk.Label(header_frame, text="🌿 GreenWorld Plant Care Companion 🌿", font=("Helvetica", 24, "bold"), bg="#388E3C", fg="white")
title.pack()

# Main content frame
main_frame = tk.Frame(root, padx=20, pady=20, bg="#E8F5E9")
main_frame.pack(expand=True, fill="both")

# Top frame for selection and image
top_frame = tk.Frame(main_frame, bg="#E8F5E9")
top_frame.pack(fill="x", pady=(0, 10))

# Left side: selection and care info
left_frame = tk.Frame(top_frame, bg="#E8F5E9")
left_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))

# Plant selection
selection_frame = tk.Frame(left_frame, bg="#E8F5E9")
selection_frame.pack(fill="x", pady=(0, 15))
tk.Label(selection_frame, text="Select a Plant:", font=("Helvetica", 16, "bold"), bg="#E8F5E9", fg="#2E7D32").pack(side="left", padx=(0, 10))
plant_var = tk.StringVar()
plant_menu = ttk.Combobox(selection_frame, textvariable=plant_var, values=get_plant_names(), state="readonly", width=25, font=("Helvetica", 14))
plant_menu.pack(side="left", expand=True, fill="x")
plant_menu.set("Select a plant...")
plant_menu.bind("<<ComboboxSelected>>", show_care_info)

# Care details
care_frame = tk.Frame(left_frame, bg="#FFFFFF", bd=2, relief="groove")
care_frame.pack(fill="both", expand=True)
tk.Label(care_frame, text="Care Details", font=("Helvetica", 14, "bold"), bg="#C8E6C9", fg="#1B5E20").pack(fill="x", pady=5)
text_care = scrolledtext.ScrolledText(care_frame, height=10, font=("Segoe UI", 13), state='disabled', wrap=tk.WORD, bg="#FFFFFF", relief="flat", bd=0, padx=10, pady=10)
text_care.pack(expand=True, fill="both")

# Right side: Image
image_frame = tk.Frame(top_frame, bg="#FFFFFF", bd=2, relief="groove", width=210, height=210)
image_frame.pack(side="left", anchor="n")
image_frame.pack_propagate(False)
label_img = tk.Label(image_frame, text="Select a plant...", font=("Helvetica", 12, "italic"), fg="#757575", bg="#FFFFFF")
label_img.pack(expand=True, fill="both")

# Notes section
notes_frame = tk.Frame(main_frame, bg="#FFF9C4", bd=2, relief="groove")
notes_frame.pack(fill="both", expand=True, pady=(10, 0))
tk.Label(notes_frame, text="📝 Personal Notes", font=("Helvetica", 14, "bold"), bg="#FFFDE7", fg="#795548").pack(pady=5)
text_note = scrolledtext.ScrolledText(notes_frame, height=4, font=("Helvetica", 12), wrap=tk.WORD, bg="#FFFFFF", relief="solid", bd=1, padx=10, pady=10)
text_note.pack(pady=10, padx=10, fill="x")
save_button = tk.Button(notes_frame, text="Save Note", command=save_note_action, bg="#388E3C", fg="white", font=("Helvetica", 12, "bold"), relief="raised", bd=3, padx=20, pady=5)
save_button.pack(pady=(1, 1))

# Status bar
label_status = tk.Label(root, text="Welcome! Select a plant to get started.", bg="#E8F5E9", font=("Helvetica", 10, "italic"), fg="#388E3C")
label_status.pack(pady=5, fill=tk.X, padx=20)

# Initial state
if get_plant_names():
    plant_var.set(get_plant_names()[0])
    show_care_info()

root.mainloop()
