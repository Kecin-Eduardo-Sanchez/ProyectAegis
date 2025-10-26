import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = "gimnasio_db.sqlite"

class FormObjetivos:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Objetivos")
        self.root.geometry("480x360")

        ttk.Label(root, text="🎯 Gestión de Objetivos", font=("Arial", 16, "bold")).pack(pady=10)

        # Variable
        self.nombre_var = tk.StringVar()

        # Frame principal
        frame = ttk.Frame(root, padding="10")
        frame.pack(fill="x")

        ttk.Label(frame, text="Nombre del objetivo:").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.nombre_var, width=40).pack(fill="x", pady=5)

        # Botones
        botones = ttk.Frame(root)
        botones.pack(pady=5)
        ttk.Button(botones, text="💾 Guardar Objetivo", command=self.guardar_objetivo).grid(row=0, column=0, padx=5)
        ttk.Button(botones, text="🗑️ Eliminar Objetivo", command=self.eliminar_objetivo).grid(row=0, column=1, padx=5)

        # Tabla
        ttk.Label(root, text="📋 Objetivos existentes:", font=("Arial", 10, "bold")).pack()
        self.tree = ttk.Treeview(root, columns=("ID", "Nombre"), show="headings", height=10)
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Nombre", width=350)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # Scrollbar
        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Cargar datos iniciales
        self.cargar_objetivos()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- GUARDAR ----------------
    def guardar_objetivo(self):
        nombre = self.nombre_var.get().strip()
        if not nombre:
            messagebox.showwarning("Campo vacío", "Por favor ingresa un nombre de objetivo.")
            return
        
        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Objetivos (nombre) VALUES (?)", (nombre,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", f"Objetivo '{nombre}' agregado correctamente.")
            self.nombre_var.set("")
            self.cargar_objetivos()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo insertar el objetivo.\n{e}")

    # ---------------- CARGAR ----------------
    def cargar_objetivos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT id_objetivo, nombre FROM Objetivos ORDER BY id_objetivo ASC")
            for row in cursor.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los objetivos.\n{e}")

    # ---------------- ELIMINAR ----------------
    def eliminar_objetivo(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Seleccion requerida", "Selecciona un objetivo para eliminar.")
            return

        id_objetivo = self.tree.item(seleccion[0])["values"][0]
        nombre = self.tree.item(seleccion[0])["values"][1]

        confirmar = messagebox.askyesno("Confirmar eliminación", f"¿Deseas eliminar el objetivo '{nombre}'?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Objetivos WHERE id_objetivo = ?", (id_objetivo,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", f"Objetivo '{nombre}' eliminado correctamente.")
            self.cargar_objetivos()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"No se puede eliminar '{nombre}' porque está siendo usado por un usuario o rutina.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar el objetivo.\n{e}")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = FormObjetivos(root)
    root.mainloop()
