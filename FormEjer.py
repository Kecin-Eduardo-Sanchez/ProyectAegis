import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = "gimnasio_db.sqlite"

class FormEjercicios:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Ejercicios")
        self.root.geometry("750x550")

        ttk.Label(root, text="🏋️‍♂️ Gestión de Ejercicios", font=("Arial", 16, "bold")).pack(pady=10)

        # Variables
        self.nombre_var = tk.StringVar()
        self.tipo_var = tk.StringVar()
        self.estimulo_principal_var = tk.StringVar()
        self.estimulo_secundario_var = tk.StringVar()

        # --- Formulario ---
        form = ttk.Frame(root, padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Nombre del ejercicio:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.nombre_var, width=40).grid(row=0, column=1, columnspan=2, sticky="ew", pady=5)

        ttk.Label(form, text="Tipo:").grid(row=1, column=0, sticky="w", pady=5)
        tipo_menu = ttk.Combobox(form, textvariable=self.tipo_var, values=["jalón", "empuje", "pierna", "cardio"], state="readonly", width=20)
        tipo_menu.grid(row=1, column=1, sticky="w")
        tipo_menu.current(0)

        ttk.Label(form, text="Estímulo principal:").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.estimulo_principal_var, width=30).grid(row=2, column=1, sticky="w")

        ttk.Label(form, text="Estímulo secundario:").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.estimulo_secundario_var, width=30).grid(row=3, column=1, sticky="w")

        ttk.Button(form, text="💾 Guardar Ejercicio", command=self.guardar_ejercicio).grid(row=4, column=0, pady=10)
        ttk.Button(form, text="🗑️ Eliminar Seleccionado", command=self.eliminar_ejercicio).grid(row=4, column=1, pady=10, sticky="w")

        # --- Tabla ---
        ttk.Label(root, text="Ejercicios registrados:", font=("Arial", 11, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(root, columns=("ID", "Nombre", "Tipo", "Principal", "Secundario"), show="headings", height=12)
        for col, width in zip(("ID", "Nombre", "Tipo", "Principal", "Secundario"), (40, 200, 80, 150, 150)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.cargar_ejercicios()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- GUARDAR ----------------
    def guardar_ejercicio(self):
        nombre = self.nombre_var.get().strip()
        tipo = self.tipo_var.get()
        principal = self.estimulo_principal_var.get().strip()
        secundario = self.estimulo_secundario_var.get().strip()

        if not nombre or not principal:
            messagebox.showwarning("Campos vacíos", "Debe ingresar al menos el nombre y el estímulo principal.")
            return

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Ejercicios (nombre, tipo, estimulo_principal, estimulo_secundario)
                VALUES (?, ?, ?, ?)
            """, (nombre, tipo, principal, secundario))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", f"Ejercicio '{nombre}' agregado correctamente.")
            self.limpiar_campos()
            self.cargar_ejercicios()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo insertar el ejercicio.\n{e}")

    # ---------------- ELIMINAR ----------------
    def eliminar_ejercicio(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Selecciona un ejercicio para eliminar.")
            return

        item = self.tree.item(seleccion[0])
        ejercicio_id = item["values"][0]
        nombre = item["values"][1]

        confirmar = messagebox.askyesno("Confirmar eliminación", f"¿Deseas eliminar el ejercicio '{nombre}'?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Ejercicios WHERE id_ejercicio = ?", (ejercicio_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", f"Ejercicio '{nombre}' eliminado correctamente.")
            self.cargar_ejercicios()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar el ejercicio.\n{e}")

    # ---------------- LIMPIAR ----------------
    def limpiar_campos(self):
        self.nombre_var.set("")
        self.tipo_var.set("jalón")
        self.estimulo_principal_var.set("")
        self.estimulo_secundario_var.set("")

    # ---------------- CARGAR ----------------
    def cargar_ejercicios(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT id_ejercicio, nombre, tipo, estimulo_principal, estimulo_secundario FROM Ejercicios")
            for row in cursor.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los ejercicios.\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FormEjercicios(root)
    root.mainloop()
