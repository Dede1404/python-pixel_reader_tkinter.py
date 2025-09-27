import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import csv
import os
from datetime import datetime

class PixelToCSVApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pembaca Pixel Gambar ke CSV")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        # Variabel untuk menyimpan gambar
        self.image = None
        self.photo_image = None
        self.tk_image = None
        self.image_path = ""
        
        # Buat frame utama
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Judul
        title_label = ttk.Label(self.main_frame, text="Pembaca Pixel Gambar ke CSV", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Frame untuk tombol
        self.button_frame = ttk.Frame(self.main_frame)
        self.button_frame.pack(fill=tk.X, pady=10)
        
        # Tombol Upload
        self.upload_btn = ttk.Button(self.button_frame, text="Upload Gambar", 
                                    command=self.upload_image)
        self.upload_btn.pack(side=tk.LEFT, padx=5)
        
        # Tombol Simpan ke CSV
        self.csv_btn = ttk.Button(self.button_frame, text="Simpan ke CSV", 
                                 command=self.save_to_csv, state=tk.DISABLED)
        self.csv_btn.pack(side=tk.LEFT, padx=5)
        
        # Tombol Reset
        self.reset_btn = ttk.Button(self.button_frame, text="Reset", 
                                   command=self.reset_app, state=tk.DISABLED)
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        # Frame untuk opsi CSV
        self.options_frame = ttk.LabelFrame(self.main_frame, text="Opsi CSV")
        self.options_frame.pack(fill=tk.X, pady=10)
        
        # Checkbox untuk pilihan data
        self.export_all_var = tk.BooleanVar(value=True)
        self.export_all_cb = ttk.Checkbutton(self.options_frame, text="Export semua pixel", 
                                            variable=self.export_all_var)
        self.export_all_cb.pack(side=tk.LEFT, padx=10)
        
        self.export_sample_var = tk.BooleanVar(value=False)
        self.export_sample_cb = ttk.Checkbutton(self.options_frame, text="Export sample (100x100 pertama)", 
                                               variable=self.export_sample_var)
        self.export_sample_cb.pack(side=tk.LEFT, padx=10)
        
        # Frame untuk gambar dan informasi
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas untuk menampilkan gambar
        self.canvas_frame = ttk.LabelFrame(self.content_frame, text="Preview Gambar")
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="white", relief=tk.SUNKEN, bd=2)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # Frame untuk informasi
        self.info_frame = ttk.LabelFrame(self.content_frame, text="Informasi & Preview Data", 
                                        width=300)
        self.info_frame.pack(side=tk.RIGHT, fill=tk.BOTH)
        self.info_frame.pack_propagate(False)
        
        # Label untuk informasi gambar
        self.info_text = tk.Text(self.info_frame, height=25, width=35, 
                                font=("Consolas", 9), wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(self.info_frame, orient=tk.VERTICAL, 
                                 command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Silakan upload gambar")
        status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def upload_image(self):
        """Membuka dialog untuk memilih dan mengupload gambar"""
        file_path = filedialog.askopenfilename(
            title="Pilih Gambar",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return
            
        try:
            # Buka gambar dengan PIL
            self.image = Image.open(file_path)
            self.image_path = file_path
            
            # Tampilkan informasi gambar
            self.display_image_info()
            
            # Tampilkan gambar di canvas
            self.display_image()
            
            # Aktifkan tombol
            self.csv_btn.config(state=tk.NORMAL)
            self.reset_btn.config(state=tk.NORMAL)
            
            # Update status
            self.status_var.set(f"Gambar berhasil diupload: {os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat gambar: {str(e)}")
            self.status_var.set("Error saat memuat gambar")
    
    def display_image_info(self):
        """Menampilkan informasi gambar di text widget"""
        width, height = self.image.size
        mode = self.image.mode
        format_img = self.image.format
        
        info = f"File: {os.path.basename(self.image_path)}\n"
        info += f"Dimensi: {width} x {height}\n"
        info += f"Mode Warna: {mode}\n"
        info += f"Format: {format_img}\n"
        info += f"Total Pixel: {width * height:,}\n\n"
        
        # Preview data pixel (10 baris pertama)
        info += "Preview Data (10x10 pertama):\n"
        info += "x,y"
        
        # Header berdasarkan mode gambar
        if mode == "L":  # Grayscale
            info += ",grayscale\n"
        elif mode == "RGB":
            info += ",red,green,blue\n"
        elif mode == "RGBA":
            info += ",red,green,blue,alpha\n"
        else:
            info += ",value\n"
        
        pixels = self.image.load()
        
        # Tampilkan sample data
        for y in range(min(10, height)):
            for x in range(min(10, width)):
                pixel_value = pixels[x, y]
                info += f"{x},{y}"
                
                if isinstance(pixel_value, int):  # Grayscale
                    info += f",{pixel_value}\n"
                else:  # RGB/RGBA
                    for value in pixel_value:
                        info += f",{value}"
                    info += "\n"
            
        info += "\nKlik pada gambar untuk melihat pixel di lokasi tertentu"
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info)
    
    def display_image(self):
        """Menampilkan gambar di canvas dengan ukuran yang sesuai"""
        # Hapus gambar sebelumnya
        self.canvas.delete("all")
        
        # Dapatkan ukuran canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1:  # Jika canvas belum di-render
            canvas_width = 500
            canvas_height = 400
            
        # Resize gambar agar sesuai dengan canvas (jaga aspect ratio)
        img_width, img_height = self.image.size
        ratio = min(canvas_width/img_width, canvas_height/img_height)
        new_size = (int(img_width * ratio), int(img_height * ratio))
        
        resized_image = self.image.resize(new_size, Image.Resampling.LANCZOS)
        self.photo_image = ImageTk.PhotoImage(resized_image)
        
        # Tampilkan gambar di tengah canvas
        x = (canvas_width - new_size[0]) // 2
        y = (canvas_height - new_size[1]) // 2
        self.tk_image = self.canvas.create_image(x, y, anchor=tk.NW, image=self.photo_image)
        
        # Simpan faktor skala untuk mapping koordinat
        self.scale_factor = ratio
    
    def on_canvas_click(self, event):
        """Menangani klik pada canvas untuk menampilkan nilai pixel"""
        if not self.image:
            return
            
        # Dapatkan koordinat klik relatif terhadap gambar
        canvas_bbox = self.canvas.bbox(self.tk_image)
        if not canvas_bbox:
            return
            
        img_x0, img_y0, img_x1, img_y1 = canvas_bbox
        
        # Periksa apakah klik berada di dalam gambar
        if (event.x < img_x0 or event.x > img_x1 or 
            event.y < img_y0 or event.y > img_y1):
            return
            
        # Hitung koordinat di gambar asli
        x_img = int((event.x - img_x0) / self.scale_factor)
        y_img = int((event.y - img_y0) / self.scale_factor)
        
        # Pastikan koordinat berada dalam batas gambar
        width, height = self.image.size
        if x_img >= width or y_img >= height:
            return
            
        # Dapatkan nilai pixel
        pixels = self.image.load()
        pixel_value = pixels[x_img, y_img]
        
        # Tampilkan informasi pixel
        info = self.info_text.get(1.0, tk.END)
        
        # Cari dan hapus informasi pixel sebelumnya (jika ada)
        lines = info.split('\n')
        new_lines = []
        pixel_info_added = False
        
        for line in lines:
            if line.startswith("Pixel terakhir diklik:"):
                new_lines.append(f"Pixel terakhir diklik: ({x_img}, {y_img}) = {pixel_value}")
                pixel_info_added = True
            else:
                new_lines.append(line)
        
        if not pixel_info_added:
            new_lines.append(f"Pixel terakhir diklik: ({x_img}, {y_img}) = {pixel_value}")
        
        info = '\n'.join(new_lines)
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info)
        
        # Update status
        self.status_var.set(f"Pixel di ({x_img}, {y_img}): {pixel_value}")
    
    def save_to_csv(self):
        """Menyimpan data pixel ke file CSV"""
        if not self.image:
            return
            
        # Tentukan nama file CSV
        base_name = os.path.splitext(os.path.basename(self.image_path))[0]
        default_filename = f"{base_name}_pixels.csv"
        
        # Dialog untuk memilih lokasi penyimpanan
        csv_path = filedialog.asksaveasfilename(
            title="Simpan CSV sebagai",
            initialfile=default_filename,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not csv_path:
            return
            
        try:
            width, height = self.image.size
            mode = self.image.mode
            pixels = self.image.load()
            
            # Tentukan batas export
            if self.export_sample_var.get():
                max_width = min(100, width)
                max_height = min(100, height)
                total_pixels = max_width * max_height
            else:
                max_width = width
                max_height = height
                total_pixels = width * height
            
            # Buat progress bar
            progress_window = tk.Toplevel(self.root)
            progress_window.title("Menyimpan ke CSV")
            progress_window.geometry("300x100")
            progress_window.transient(self.root)
            progress_window.grab_set()
            
            progress_label = ttk.Label(progress_window, text="Menyimpan data pixel...")
            progress_label.pack(pady=10)
            
            progress = ttk.Progressbar(progress_window, orient=tk.HORIZONTAL, 
                                     length=250, mode='determinate')
            progress.pack(pady=10)
            progress_window.update()
            
            # Tulis data ke CSV
            with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Header berdasarkan mode gambar
                if mode == "L":  # Grayscale
                    writer.writerow(['x', 'y', 'grayscale'])
                elif mode == "RGB":
                    writer.writerow(['x', 'y', 'red', 'green', 'blue'])
                elif mode == "RGBA":
                    writer.writerow(['x', 'y', 'red', 'green', 'blue', 'alpha'])
                else:
                    writer.writerow(['x', 'y', 'value'])
                
                # Tulis data pixel
                count = 0
                for y in range(max_height):
                    for x in range(max_width):
                        pixel_value = pixels[x, y]
                        
                        if isinstance(pixel_value, int):  # Grayscale
                            writer.writerow([x, y, pixel_value])
                        else:  # RGB/RGBA
                            row = [x, y]
                            for value in pixel_value:
                                row.append(value)
                            writer.writerow(row)
                        
                        count += 1
                        # Update progress bar setiap 1000 pixel
                        if count % 1000 == 0:
                            progress['value'] = (count / total_pixels) * 100
                            progress_window.update()
            
            # Tutup progress window
            progress_window.destroy()
            
            # Tampilkan informasi hasil
            file_size = os.path.getsize(csv_path) / 1024  # Size dalam KB
            messagebox.showinfo("Sukses", 
                               f"Data berhasil disimpan ke:\n{csv_path}\n\n"
                               f"Jumlah pixel: {total_pixels:,}\n"
                               f"Ukuran file: {file_size:.2f} KB")
            
            self.status_var.set(f"CSV berhasil disimpan: {os.path.basename(csv_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan CSV: {str(e)}")
            self.status_var.set("Error saat menyimpan CSV")
    
    def reset_app(self):
        """Mengreset aplikasi ke keadaan awal"""
        self.image = None
        self.photo_image = None
        self.tk_image = None
        self.image_path = ""
        
        self.canvas.delete("all")
        self.info_text.delete(1.0, tk.END)
        self.csv_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.DISABLED)
        self.status_var.set("Silakan upload gambar")
    
    def on_resize(self, event):
        """Menangani event resize window"""
        if self.image:
            self.display_image()

def main():
    # Pastikan Pillow terinstall
    try:
        from PIL import Image, ImageTk
    except ImportError:
        print("Pillow belum terinstall. Install dengan: pip install pillow")
        return
    
    # Buat window utama
    root = tk.Tk()
    app = PixelToCSVApp(root)
    
    # Bind event resize
    root.bind("<Configure>", app.on_resize)
    
    # Jalankan aplikasi
    root.mainloop()

if __name__ == "__main__":
    main()