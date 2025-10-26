import tkinter as tk
from tkinter import ttk
import time
import subprocess

def abrir_login():
    root.destroy()
    subprocess.Popen(["python", "Login.py"])

# Ventana de carga
root = tk.Tk()
root.title("Cargando Sistema")
width, height = 600, 300
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
x = (screen_width - width) // 2
y = (screen_height - height) // 2
root.geometry(f"{width}x{height}+{x}+{y}")
root.resizable(False, False)
root.configure(bg="#1E1E1E")

# Título y subtítulo
tk.Label(root, text="Aegis Gym", font=("Arial", 28, "bold"), fg="#FFD700", bg="#1E1E1E").pack(pady=(30,10))
tk.Label(root, text="Cargando sistema...", font=("Arial", 18), fg="white", bg="#1E1E1E").pack(pady=(0,20))

# Barra de progreso estilizada
style = ttk.Style()
style.theme_use('clam')
style.configure("TProgressbar", troughcolor='#333333', background='#FFD700', thickness=20)
progress = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate", style="TProgressbar")
progress.pack(pady=10)

# Simular carga
def simular_carga():
    for i in range(101):
        progress["value"] = i
        root.update_idletasks()
        time.sleep(0.02)
    abrir_login()

root.after(100, simular_carga)
root.mainloop()
