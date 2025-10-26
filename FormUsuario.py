import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

# Ruta de la base de datos
DB_PATH = "gimnasio_db.sqlite"

class FormUsuarios:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Usuarios")
        self.root.geometry("1000x600")

        ttk.Label(root, text="👤 Registro de Usuarios", font=("Arial", 18, "bold")).pack(pady=10)

        # Variables
        self.id_usuario = tk.StringVar()
        self.nombres = tk.StringVar()
        self.apellidos = tk.StringVar()
        self.fecha_nac = tk.StringVar()
        self.peso = tk.DoubleVar()
        self.altura = tk.DoubleVar()
        self.objetivo = tk.StringVar()
        self.rol = tk.StringVar()
        self.disponibilidad = tk.StringVar()
        self.correo = tk.StringVar()
        self.contraseña = tk.StringVar()

        # Frame principal
        form = ttk.Frame(root, padding=10)
        form.pack(fill="x")

        # Campos de texto
        labels = [
            ("Cédula:", self.id_usuario),
            ("Nombres:", self.nombres),
            ("Apellidos:", self.apellidos),
            ("Fecha Nac. (YYYY-MM-DD):", self.fecha_nac),
            ("Peso (kg):", self.peso),
            ("Altura (m):", self.altura),
            ("Disponibilidad:", self.disponibilidad),
            ("Correo:", self.correo),
            ("Contraseña:", self.contraseña)
        ]

        for i, (label, var) in enumerate(labels):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=4)
            ttk.Entry(form, textvariable=var, width=30).grid(row=i, column=1, sticky="w")

        # Combobox de objetivo y rol
        ttk.Label(form, text="Objetivo:").grid(row=0, column=2, sticky="w", padx=10)
        self.combo_objetivo = ttk.Combobox(form, textvariable=self.objetivo, state="readonly", width=30)
        self.combo_objetivo.grid(row=0, column=3, sticky="w")

        ttk.Label(form, text="Rol:").grid(row=1, column=2, sticky="w", padx=10)
        self.combo_rol = ttk.Combobox(form, textvariable=self.rol, state="readonly", width=30)
        self.combo_rol.grid(row=1, column=3, sticky="w")

        # Botones
        ttk.Button(form, text="💾 Registrar Usuario", command=self.guardar_usuario).grid(row=10, column=0, pady=10)
        ttk.Button(form, text="🗑️ Eliminar Usuario", command=self.eliminar_usuario).grid(row=10, column=1, pady=10)

        # Tabla de usuarios
        ttk.Label(root, text="📋 Usuarios registrados:", font=("Arial", 11, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(root, columns=("ID", "Nombre", "Rol", "Objetivo", "Correo"), show="headings", height=15)
        for col, width in zip(("ID", "Nombre", "Rol", "Objetivo", "Correo"), (90, 200, 120, 150, 200)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Inicialización
        self.cargar_comboboxes()
        self.cargar_usuarios()

    # ---------------- CONEXIÓN ----------------
    def conectar(self):
        return sqlite3.connect(DB_PATH)

    # ---------------- CARGAR COMBOBOXES ----------------
    def cargar_comboboxes(self):
        try:
            conn = self.conectar()
            cur = conn.cursor()

            cur.execute("SELECT id_objetivo, nombre FROM Objetivos")
            objetivos = cur.fetchall()
            self.objetivos = {nombre: oid for oid, nombre in objetivos}
            self.combo_objetivo["values"] = list(self.objetivos.keys())

            cur.execute("SELECT id_rol, nombre FROM Roles")
            roles = cur.fetchall()
            self.roles = {nombre: rid for rid, nombre in roles}
            self.combo_rol["values"] = list(self.roles.keys())

            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {e}")

    # ---------------- GUARDAR ----------------
    def guardar_usuario(self):
        if not self.id_usuario.get() or not self.nombres.get() or not self.correo.get():
            messagebox.showwarning("Campos incompletos", "Completa todos los campos obligatorios.")
            return

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Usuarios 
                (id_usuario, nombres, apellidos, fecha_nacimiento, peso, altura, objetivo_id, disponibilidad, rol_id, correo, contraseña)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.id_usuario.get(),
                self.nombres.get(),
                self.apellidos.get(),
                self.fecha_nac.get(),
                self.peso.get(),
                self.altura.get(),
                self.objetivos.get(self.objetivo.get()),
                self.disponibilidad.get(),
                self.roles.get(self.rol.get()),
                self.correo.get(),
                self.contraseña.get()
            ))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Usuario registrado correctamente.")
            self.cargar_usuarios()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "El usuario ya existe o el correo está duplicado.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo guardar el usuario: {e}")

    # ---------------- CARGAR ----------------
    def cargar_usuarios(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("""
                SELECT Usuarios.id_usuario,
                       Usuarios.nombres || ' ' || Usuarios.apellidos AS nombre_completo,
                       Roles.nombre AS rol,
                       Objetivos.nombre AS objetivo,
                       Usuarios.correo
                FROM Usuarios
                LEFT JOIN Roles ON Usuarios.rol_id = Roles.id_rol
                LEFT JOIN Objetivos ON Usuarios.objetivo_id = Objetivos.id_objetivo
            """)
            for row in cur.fetchall():
                self.tree.insert("", tk.END, values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los usuarios: {e}")

    # ---------------- ELIMINAR ----------------
    def eliminar_usuario(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Selección requerida", "Selecciona un usuario para eliminar.")
            return

        id_usuario = self.tree.item(sel[0])["values"][0]
        confirmar = messagebox.askyesno("Confirmar", "¿Deseas eliminar este usuario?")
        if not confirmar:
            return

        try:
            conn = self.conectar()
            cur = conn.cursor()
            cur.execute("DELETE FROM Usuarios WHERE id_usuario = ?", (id_usuario,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Eliminado", "Usuario eliminado correctamente.")
            self.cargar_usuarios()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = FormUsuarios(root)
    root.mainloop()
