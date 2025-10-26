import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

DB_PATH = "gimnasio_db.sqlite"

class FormUsuarioRutina:
    def __init__(self, root):
        self.root = root
        self.root.title("Asignar Rutinas a Usuarios")
        self.root.geometry("850x500")

        ttk.Label(root, text="🏋️ Asignación de Rutinas a Usuarios", font=("Arial", 16, "bold")).pack(pady=10)

        # Variables
        self.usuario = tk.StringVar()
        self.rutina = tk.StringVar()

        frame = ttk.Frame(root, padding="10")
        frame.pack(fill="x")

        # Campos
        ttk.Label(frame, text="👤 Usuario:").grid(row=0, column=0, sticky="w", pady=5)
        self.combo_usuario = ttk.Combobox(frame, textvariable=self.usuario, width=40, state="readonly")
        self.combo_usuario.grid(row=0, column=1, padx=10)

        ttk.Label(frame, text="📋 Rutina:").grid(row=1, column=0, sticky="w", pady=5)
        self.combo_rutina = ttk.Combobox(frame, textvariable=self.rutina, width=40, state="readonly")
        self.combo_rutina.grid(row=1, column=1, padx=10)

        # Botones
        ttk.Button(frame, text="💾 Asignar Rutina", command=self.asignar_rutina).grid(row=2, column=0, pady=10)
        ttk.Button(frame, text="🗑️ Eliminar Asignación", command=self.eliminar_asignacion).grid(row=2, column=1, pady=10)

        # Tabla
        ttk.Label(root, text="📜 Rutinas asignadas:", font=("Arial", 11, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(root, columns=("Usuario", "Rutina", "Fecha"), show="headings", height=15)
        for col, width in zip(("Usuario", "Rutina", "Fecha"), (250, 350, 150)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.cargar_comboboxes()
        self.cargar_asignaciones()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- CARGAR COMBOBOXES ----------------
    def cargar_comboboxes(self):
        try:
            conn = self.conectar()
            cur = conn.cursor()

            # Cargar usuarios
            cur.execute("SELECT id_usuario, nombres || ' ' || apellidos FROM Usuarios ORDER BY nombres ASC")
            usuarios = cur.fetchall()
            self.usuarios = {nombre: uid for uid, nombre in usuarios}
            self.combo_usuario["values"] = list(self.usuarios.keys())

            # Cargar rutinas
            cur.execute("SELECT id_rutina, descripcion FROM Rutinas ORDER BY id_rutina ASC")
            rutinas = cur.fetchall()
            self.rutinas = {desc: rid for rid, desc in rutinas}
            self.combo_rutina["values"] = list(self.rutinas.keys())

            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {e}")

    # ---------------- ASIGNAR RUTINA ----------------
    def asignar_rutina(self):
        if not self.usuario.get() or not self.rutina.get():
            messagebox.showwarning("Campos incompletos", "Selecciona un usuario y una rutina.")
            return

        usuario_id = self.usuarios.get(self.usuario.get())
        rutina_id = self.rutinas.get(self.rutina.get())
        fecha = datetime.now().strftime("%Y-%m-%d")

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO UsuarioRutina (id_usuario, id_rutina, fecha_asignacion)
                VALUES (?, ?, ?)
            """, (usuario_id, rutina_id, fecha))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", f"Rutina asignada correctamente a {self.usuario.get()}.")
            self.cargar_asignaciones()
        except sqlite3.IntegrityError:
            messagebox.showwarning("Duplicado", "Este usuario ya tiene asignada esta rutina.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo asignar la rutina: {e}")

    # ---------------- CARGAR ASIGNACIONES ----------------
    def cargar_asignaciones(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                SELECT u.nombres || ' ' || u.apellidos, r.descripcion, ur.fecha_asignacion
                FROM UsuarioRutina ur
                JOIN Usuarios u ON u.id_usuario = ur.id_usuario
                JOIN Rutinas r ON r.id_rutina = ur.id_rutina
                ORDER BY ur.fecha_asignacion DESC
            """)
            for row in cur.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar las asignaciones: {e}")

    # ---------------- ELIMINAR ASIGNACIÓN ----------------
    def eliminar_asignacion(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección requerida", "Selecciona una asignación para eliminar.")
            return

        datos = self.tree.item(sel[0])["values"]
        usuario_nombre, rutina_desc = datos[0], datos[1]

        confirmar = messagebox.askyesno("Confirmar eliminación",
            f"¿Deseas eliminar la rutina '{rutina_desc}' asignada a {usuario_nombre}?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                DELETE FROM UsuarioRutina
                WHERE id_usuario = (SELECT id_usuario FROM Usuarios WHERE nombres || ' ' || apellidos = ?)
                  AND id_rutina = (SELECT id_rutina FROM Rutinas WHERE descripcion = ?)
            """, (usuario_nombre, rutina_desc))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", "Asignación eliminada correctamente.")
            self.cargar_asignaciones()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar la asignación: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = FormUsuarioRutina(root)
    root.mainloop()
