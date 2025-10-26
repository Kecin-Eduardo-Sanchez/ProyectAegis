import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = "gimnasio_db.sqlite"

class FormRutinas:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Rutinas")
        self.root.geometry("850x550")

        ttk.Label(root, text="📋 Gestión de Rutinas", font=("Arial", 16, "bold")).pack(pady=10)

        # Variables
        self.objetivo_var = tk.StringVar()
        self.dias_var = tk.IntVar()
        self.descripcion_var = tk.StringVar()

        # --- Frame formulario ---
        form = ttk.Frame(root, padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Objetivo:").grid(row=0, column=0, sticky="w", pady=5)
        self.combo_objetivo = ttk.Combobox(form, textvariable=self.objetivo_var, state="readonly", width=30)
        self.combo_objetivo.grid(row=0, column=1, sticky="w")

        ttk.Label(form, text="Días por semana:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.dias_var, width=10).grid(row=1, column=1, sticky="w")

        ttk.Label(form, text="Descripción:").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.descripcion_var, width=60).grid(row=2, column=1, sticky="w")

        ttk.Button(form, text="💾 Guardar Rutina", command=self.guardar_rutina).grid(row=3, column=0, pady=10)
        ttk.Button(form, text="🗑️ Eliminar Seleccionada", command=self.eliminar_rutina).grid(row=3, column=1, pady=10, sticky="w")

        # --- Tabla ---
        ttk.Label(root, text="Rutinas registradas:", font=("Arial", 11, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(root, columns=("ID", "Objetivo", "Días", "Descripción"), show="headings", height=12)
        for col, width in zip(("ID", "Objetivo", "Días", "Descripción"), (40, 200, 80, 400)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.cargar_objetivos()
        self.cargar_rutinas()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- CARGAR OBJETIVOS ----------------
    def cargar_objetivos(self):
        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("SELECT id_objetivo, nombre FROM Objetivos")
            self.objetivos = {nombre: oid for oid, nombre in cur.fetchall()}
            conn.close()

            if self.objetivos:
                self.combo_objetivo["values"] = list(self.objetivos.keys())
                self.combo_objetivo.current(0)
            else:
                self.combo_objetivo["values"] = ["(Sin objetivos disponibles)"]
                self.combo_objetivo.current(0)
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los objetivos.\n{e}")

    # ---------------- GUARDAR ----------------
    def guardar_rutina(self):
        objetivo_nombre = self.objetivo_var.get()
        if objetivo_nombre not in self.objetivos:
            messagebox.showwarning("Objetivo no válido", "Selecciona un objetivo válido.")
            return

        objetivo_id = self.objetivos[objetivo_nombre]
        dias = self.dias_var.get()
        descripcion = self.descripcion_var.get().strip()

        if dias <= 0 or not descripcion:
            messagebox.showwarning("Campos inválidos", "Ingresa una cantidad de días válida y una descripción.")
            return

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Rutinas (objetivo_id, dias, descripcion)
                VALUES (?, ?, ?)
            """, (objetivo_id, dias, descripcion))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Rutina registrada correctamente.")
            self.limpiar_campos()
            self.cargar_rutinas()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo guardar la rutina.\n{e}")

    # ---------------- ELIMINAR ----------------
    def eliminar_rutina(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección requerida", "Selecciona una rutina para eliminar.")
            return

        item = self.tree.item(sel[0])
        rid = item["values"][0]
        descripcion = item["values"][3]

        confirmar = messagebox.askyesno("Confirmar", f"¿Deseas eliminar la rutina '{descripcion}'?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("DELETE FROM Rutinas WHERE id_rutina = ?", (rid,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", "Rutina eliminada correctamente.")
            self.cargar_rutinas()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar la rutina.\n{e}")

    # ---------------- LIMPIAR ----------------
    def limpiar_campos(self):
        self.descripcion_var.set("")
        self.dias_var.set(3)
        if self.objetivos:
            self.combo_objetivo.current(0)

    # ---------------- CARGAR RUTINAS ----------------
    def cargar_rutinas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                SELECT r.id_rutina, o.nombre, r.dias, r.descripcion
                FROM Rutinas r
                JOIN Objetivos o ON r.objetivo_id = o.id_objetivo
            """)
            for row in cur.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar las rutinas.\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FormRutinas(root)
    root.mainloop()
