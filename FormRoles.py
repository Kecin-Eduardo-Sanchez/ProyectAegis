import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = "gimnasio_db.sqlite"

class FormRoles:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Roles")
        self.root.geometry("460x340")

        ttk.Label(root, text="📋 Gestión de Roles", font=("Arial", 16, "bold")).pack(pady=10)

        # Variable
        self.nombre_var = tk.StringVar()

        # Frame de formulario
        frame = ttk.Frame(root, padding="10")
        frame.pack(fill="x")

        ttk.Label(frame, text="Nombre del Rol:").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.nombre_var, width=40).pack(fill="x", pady=5)

        # Botones
        botones = ttk.Frame(root)
        botones.pack(pady=5)
        ttk.Button(botones, text="💾 Guardar Rol", command=self.guardar_rol).grid(row=0, column=0, padx=5)
        ttk.Button(botones, text="🗑️ Eliminar Rol", command=self.eliminar_rol).grid(row=0, column=1, padx=5)

        # Tabla
        ttk.Label(root, text="📋 Roles existentes:", font=("Arial", 10, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(root, columns=("ID", "Nombre"), show="headings", height=10)
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Nombre", width=320, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # Scrollbar
        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Cargar datos iniciales
        self.cargar_roles()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- GUARDAR ----------------
    def guardar_rol(self):
        nombre = self.nombre_var.get().strip()
        if not nombre:
            messagebox.showwarning("Campo vacío", "Por favor escribe un nombre de rol.")
            return
        
        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Roles (nombre) VALUES (?)", (nombre,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", f"Rol '{nombre}' agregado correctamente.")
            self.nombre_var.set("")
            self.cargar_roles()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"El rol '{nombre}' ya existe.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo insertar el rol.\n{e}")

    # ---------------- CARGAR ----------------
    def cargar_roles(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT id_rol, nombre FROM Roles ORDER BY id_rol ASC")
            for row in cursor.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los roles.\n{e}")

    # ---------------- ELIMINAR ----------------
    def eliminar_rol(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Selecciona un rol para eliminar.")
            return

        id_rol = self.tree.item(seleccion[0])["values"][0]
        nombre = self.tree.item(seleccion[0])["values"][1]

        confirmar = messagebox.askyesno("Confirmar eliminación", f"¿Deseas eliminar el rol '{nombre}'?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Roles WHERE id_rol = ?", (id_rol,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", f"Rol '{nombre}' eliminado correctamente.")
            self.cargar_roles()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"No se puede eliminar el rol '{nombre}' porque está asignado a uno o más usuarios.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar el rol.\n{e}")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = FormRoles(root)
    root.mainloop()
