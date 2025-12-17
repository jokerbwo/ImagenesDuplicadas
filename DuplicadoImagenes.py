import tkinter as tk
from tkinter import filedialog, ttk
import os
import hashlib
import shutil
import time

IMAGE_EXTENSIONS = ['.heic', '.heif', '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp']

def calculate_file_hash(filepath, block_size=65536):
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            buf = f.read(block_size)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(block_size)
            return hasher.hexdigest()
    except Exception as e:
        print(f"Error al leer el archivo {filepath}: {e}")
        return None
    
def select_source_folder():
    folder = filedialog.askdirectory(title="1. Seleccionar Carpeta Origen (Buscar Duplicados Aquí)")
    if folder:
        source_dir_var.set(folder)
        source_label.config(text=f"Origen: {os.path.basename(folder)}")
        update_status("Carpeta origen seleccionada. Ahora selecciona el destino.", "black")
            
def select_destination_folder():
    folder = filedialog.askdirectory(title="2. Seleccionar Carpeta Destino (Duplicados Irán Aquí)")
    if folder:
        dest_dir_var.set(folder)
        dest_label.config(text=f"Destino: {os.path.basename(folder)}")
        update_status("Carpeta destino seleccionada. Listo para ejecutar.", "black")

def find_and_move_duplicates():
    source_folder = source_dir_var.get() 
    dest_folder = dest_dir_var.get()

    if not os.path.isdir(source_folder) or source_folder == "No seleccionada":
        update_status("Error: Por favor, selecciona una Carpeta Origen válida.", "red")
        return
    if not os.path.isdir(dest_folder) or dest_folder == "No seleccionada":
        update_status("Error: Por favor, selecciona una Carpeta Destino válida.", "red")
        return
    if source_folder == dest_folder:
        update_status("Error: Origen y Destino no pueden ser la misma carpeta.", "red")
        return
    
    update_status("Analizando archivos...", "blue")

     # Diccionario para almacenar archivos por su hash: {hash: [ruta1, ruta2, ...]}
    hashes = {}
    total_files = 0
    duplicates_moved = 0
    errors = 0

    try:
        for filename in os.listdir(source_folder):
            if not any(filename.low().endwith(ext) for ext in IMAGE_EXTENSIONS):
                continue
            filepath = os.path.join(source_folder, filename)
            if not os.path.isfile(filepath):
                continue
            total_files += 1

            file_hash = calculate_file_hash(filepath)
            if file_hash:
                if file_hash not in hashes:
                    hashes[file_hash].append(filepath)

                if total_files % 20 == 0:
                    update_status(f"Analizando: {total_files} archivos procesados...", "blue")
            else:
                errors += 1

        for file_hash, file_list in hashes.items():
            if len(file_list) > 1:
                files_to_move = file_list[1:]

                for file_to_move in files_to_move:
                    try:
                        destination_path = os.path.join(dest_folder, os.path.basename(file_to_move))
                        if os.path.exists(destination_path):
                            name, ext = os.path.splitext(destination_path)
                            destination_path = f"{name}_{time.strftime('%Y%m%d%H%M%S')}{ext}"
                        
                        shutil.move(file_to_move, destination_path)
                        duplicates_moved += 1
                        print(f"Movido duplicado: {os.path.basename(file_to_move)}")
                    except Exception as e:
                        print(f"Error al mover {file_to_move}: {e}")
                        errors += 1

        final_message = f"Proceso completado. Archivos analizados: {total_files}. Duplicados movidos: {duplicates_moved}. Errores: {errors}."
        update_status(final_message, "green")                
    
    except Exception as e:
        update_status(f"Ocurrió un error inesperado: {e}", "red")

def update_status(message, color="black"):
    estado_label.config(text= message, foreground = color)
    ventana.update_idletasks()

# --- Configuración de la Ventana Principal ---
ventana = tk.Tk()
ventana.title("Gestor de Duplicados de Imágenes")
ventana.geometry("550x330")
ventana.resizable(False, False)

# Estilos
estilo = ttk.Style()
estilo.configure("TButton", padding=10, font=('Arial', 11, 'bold'))
estilo.configure("TLabel", font=('Arial', 10))
estilo.configure("Folder.TLabel", font=('Arial', 10, 'italic'), foreground='gray')

# Variables de estado
source_dir_var = tk.StringVar(ventana, value="No seleccionada")
dest_dir_var = tk.StringVar(ventana, value="No seleccionada")

# Marco principal
main_frame = ttk.Frame(ventana, padding="20 20 20 20")
main_frame.pack(fill='both', expand=True)

# 1. Selector de Carpeta Origen
source_btn = ttk.Button(main_frame, text="1. Seleccionar Carpeta Origen (Imágenes a Analizar)", command=select_source_folder)
source_btn.pack(pady=(10, 5), fill='x')

source_label = ttk.Label(main_frame, textvariable=source_dir_var, style="Folder.TLabel")
source_label.pack()

# 2. Selector de Carpeta Destino
dest_btn = ttk.Button(main_frame, text="2. Seleccionar Carpeta Destino (Duplicados)", command=select_destination_folder)
dest_btn.pack(pady=(15, 5), fill='x')

dest_label = ttk.Label(main_frame, textvariable=dest_dir_var, style="Folder.TLabel")
dest_label.pack()

# Separador
ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=15)

# 3. Botón de Ejecución
convertir_boton = ttk.Button(main_frame, text="3. Encontrar y Mover Duplicados", command=find_and_move_duplicates)
convertir_boton.pack(pady=10, fill='x')

# Etiqueta para mostrar el estado
estado_label = ttk.Label(main_frame, text="Pasos: 1. Origen, 2. Destino, 3. Ejecutar.", font=('Arial', 12, 'bold'))
estado_label.pack(pady=(5, 0))

ventana.mainloop()