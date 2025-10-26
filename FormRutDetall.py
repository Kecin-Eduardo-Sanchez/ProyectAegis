import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = "gimnasio_db.sqlite"

class FormRutinaDetallada:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Rutinas Detalladas")
        self.root.geometry("950x600")

        ttk.Label(root, text="🏋️‍♂️ Asignar Ejercicios a Rutina", font=("Arial", 16, "bold")).pack(pady=10)

        # Variables
        self.rutina_var = tk.StringVar()
        self.ejercicio_var = tk.StringVar()
        self.dia_var = tk.IntVar()
        self.series_var = tk.IntVar()
        self.reps_var = tk.IntVar()
        self.peso_var = tk.DoubleVar()
        self.descanso_var = tk.IntVar()

        # Frame del formulario
        form = ttk.Frame(root, padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Rutina:").grid(row=0, column=0, sticky="w", pady=5)
        self.combo_rutina = ttk.Combobox(form, textvariable=self.rutina_var, state="readonly", width=40)
        self.combo_rutina.grid(row=0, column=1, sticky="w")

        ttk.Label(form, text="Ejercicio:").grid(row=1, column=0, sticky="w", pady=5)
        self.combo_ejercicio = ttk.Combobox(form, textvariable=self.ejercicio_var, state="readonly", width=40)
        self.combo_ejercicio.grid(row=1, column=1, sticky="w")

        ttk.Label(form, text="Día (1-7):").grid(row=0, column=2, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.dia_var, width=10).grid(row=0, column=3, sticky="w")

        ttk.Label(form, text="Series:").grid(row=1, column=2, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.series_var, width=10).grid(row=1, column=3, sticky="w")

        ttk.Label(form, text="Reps:").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.reps_var, width=10).grid(row=2, column=1, sticky="w")

        ttk.Label(form, text="Peso (kg):").grid(row=2, column=2, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.peso_var, width=10).grid(row=2, column=3, sticky="w")

        ttk.Label(form, text="Descanso (seg):").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.descanso_var, width=10).grid(row=3, column=1, sticky="w")

        ttk.Button(form, text="💾 Guardar Ejercicio", command=self.guardar_detalle).grid(row=4, column=0, pady=10)
        ttk.Button(form, text="🗑️ Eliminar Seleccionado", command=self.eliminar_detalle).grid(row=4, column=1, pady=10)

        # Tabla
        ttk.Label(root, text="Ejercicios asignados a la rutina:", font=("Arial", 11, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(root, columns=("ID", "Rutina", "Día", "Ejercicio", "Series", "Reps", "Peso", "Descanso"), show="headings", height=15)
        for col, width in zip(("ID", "Rutina", "Día", "Ejercicio", "Series", "Reps", "Peso", "Descanso"),
                              (40, 200, 50, 200, 70, 70, 70, 90)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.cargar_comboboxes()
        self.cargar_detalles()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- CARGAR COMBOBOXES ----------------
    def cargar_comboboxes(self):
        try:
            conn = self.conectar()
            cur = conn.cursor()

            # Rutinas
            cur.execute("SELECT id_rutina, descripcion FROM Rutinas")
            rutinas = cur.fetchall()
            self.rutinas = {desc: rid for rid, desc in rutinas}
            self.combo_rutina["values"] = list(self.rutinas.keys())

            # Ejercicios
            cur.execute("SELECT id_ejercicio, nombre FROM Ejercicios")
            ejercicios = cur.fetchall()
            self.ejercicios = {nombre: eid for eid, nombre in ejercicios}
            self.combo_ejercicio["values"] = list(self.ejercicios.keys())

            if rutinas:
                self.combo_rutina.current(0)
            if ejercicios:
                self.combo_ejercicio.current(0)

            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar datos.\n{e}")

    # ---------------- GUARDAR DETALLE ----------------
    def guardar_detalle(self):
        rutina_nombre = self.rutina_var.get()
        ejercicio_nombre = self.ejercicio_var.get()

        if not rutina_nombre or not ejercicio_nombre:
            messagebox.showwarning("Campos vacíos", "Selecciona rutina y ejercicio.")
            return

        datos = (
            self.rutinas[rutina_nombre],
            self.dia_var.get(),
            self.ejercicios[ejercicio_nombre],
            self.series_var.get(),
            self.reps_var.get(),
            self.peso_var.get(),
            self.descanso_var.get()
        )

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO RutinaDetallada (id_rutina, dia, id_ejercicio, series, repeticiones, peso_recomendado, descanso_segundos)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, datos)
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Ejercicio asignado correctamente.")
            self.cargar_detalles()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo guardar el detalle.\n{e}")

    # ---------------- CARGAR DETALLES ----------------
    def cargar_detalles(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                SELECT rd.id_detalle, r.descripcion, rd.dia, e.nombre,
                       rd.series, rd.repeticiones, rd.peso_recomendado, rd.descanso_segundos
                FROM RutinaDetallada rd
                JOIN Rutinas r ON rd.id_rutina = r.id_rutina
                JOIN Ejercicios e ON rd.id_ejercicio = e.id_ejercicio
                ORDER BY r.id_rutina, rd.dia
            """)
            for row in cur.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los detalles.\n{e}")

    # ---------------- ELIMINAR DETALLE ----------------
    def eliminar_detalle(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección requerida", "Selecciona un ejercicio asignado.")
            return

        item = self.tree.item(sel[0])
        id_detalle = item["values"][0]
        confirmar = messagebox.askyesno("Confirmar", "¿Deseas eliminar este registro?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("DELETE FROM RutinaDetallada WHERE id_detalle = ?", (id_detalle,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", "Ejercicio eliminado correctamente.")
            self.cargar_detalles()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar el registro.\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = FormRutinaDetallada(root)
    root.mainloop()
