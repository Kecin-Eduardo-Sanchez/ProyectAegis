import tkinter as tk
from tkinter import messagebox
import sqlite3
import webbrowser
import subprocess

DB_PATH = "gimnasio_db.sqlite"
VIDEO_YOUTUBE = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  

# Función para abrir formularios .py
def abrir_formulario(nombre_formulario):
    rutas = {
        "Ejercicio": "FormEjer.py",
        "Rutina Detallada": "FormRutDetall.py",
        "Rutina": "FormRut.py",
        "Objetivos": "FormObj.py",
        "Roles": "FormRoles.py",
        "Usuario": "FormUsuario.py",
        "UsuarioRutina": "FormUsRutina.py"
    }
    archivo = rutas.get(nombre_formulario)
    if archivo:
        try:
            subprocess.Popen(["python", archivo])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir {archivo}\n{e}")
    else:
        messagebox.showwarning("Advertencia", f"No se encontró ruta para {nombre_formulario}")

# Panel administrador
def mostrar_admin():
    admin_win = tk.Toplevel(root)
    admin_win.title("Panel Administrador")
    admin_win.geometry("800x600")
    admin_win.resizable(False, False)

    tk.Label(admin_win, text="Panel de Administrador", font=("Arial", 20)).pack(pady=20)

    botones = [
        "Ejercicio",
        "Rutina Detallada",
        "Rutina",
        "Objetivos",
        "Roles",
        "Usuario",
        "UsuarioRutina"
    ]

    frame_botones = tk.Frame(admin_win)
    frame_botones.pack(pady=20)

    for i, b in enumerate(botones):
        btn = tk.Button(frame_botones, text=b, width=25, height=2,
                        command=lambda b=b: abrir_formulario(b))
        btn.grid(row=i//2, column=i%2, padx=20, pady=10)

# Función de login
def login():
    correo = entry_correo.get()
    contraseña = entry_contraseña.get()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT R.nombre, U.contraseña
        FROM Usuarios U
        JOIN Roles R ON U.rol_id = R.id_rol
        WHERE U.correo=?
    """, (correo,))
    
    result = cursor.fetchone()
    conn.close()

    if result:
        rol, contraseña_db = result
        if contraseña == contraseña_db:  # Ideal: usar hash
            messagebox.showinfo("Login exitoso", f"Bienvenido, tu rol es {rol}")
            if rol.lower() == "usuario":
                webbrowser.open(VIDEO_YOUTUBE)
            elif rol.lower() == "administrador":
                mostrar_admin()
        else:
            messagebox.showerror("Error", "Contraseña incorrecta")
    else:
        messagebox.showerror("Error", "Usuario no encontrado")


# Ventana de login
root = tk.Tk()
root.title("Login")
root.geometry("400x250")
root.resizable(False, False)

tk.Label(root, text="Correo").pack(pady=(30,5))
entry_correo = tk.Entry(root, width=30)
entry_correo.pack()

tk.Label(root, text="Contraseña").pack(pady=(10,5))
entry_contraseña = tk.Entry(root, show="*", width=30)
entry_contraseña.pack()

tk.Button(root, text="Ingresar", command=login, width=15).pack(pady=20)

root.mainloop()
