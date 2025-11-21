from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image

# --- KONFIGURASI APLIKASI ---
app = Flask(__name__, static_folder='static')
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static/uploads')

# Pastikan folder uploads ada
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Kunci rahasia sangat penting untuk 'flash messages'
app.secret_key = 'KUNCI_RAHASIA_SUPER_AMAN_12345' 

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    """Memeriksa ekstensi file yang diizinkan."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- FUNGSI INTI: SIMULASI PEMAMPATAN FRAKTAL ---
def fractal_compress_simulate(image_path):
    """
    Fungsi ini mensimulasikan proses pemampatan fraktal.
    Ganti dengan implementasi algoritma fraktal Anda yang sebenarnya.
    """
    try:
        # Buka gambar dan konversi ke Grayscale (L) untuk simulasi fraktal sederhana
        img = Image.open(image_path).convert('L') 
        width, height = img.size
        
        # 1. Simulasikan Kompresi
        # Mengecilkan (kontraksi) lalu membesarkan kembali (rekonstruksi)
        compressed_img = img.resize((width // 4, height // 4), Image.Resampling.LANCZOS)
        compressed_img = compressed_img.resize((width, height), Image.Resampling.NEAREST)
        
        # 2. Simulasikan Matriks (IFS Code)
        # Menghasilkan matriks dummy (5x5, nilai random) sebagai representasi transformasi
        matrix_data = np.random.uniform(0.0001, 10.0001, (5, 5))
        
        # 3. Simpan Gambar Hasil
        base, ext = os.path.splitext(os.path.basename(image_path))
        compressed_filename = f"compressed_{base}_{np.random.randint(1000)}.png"
        compressed_path = os.path.join(app.config['UPLOAD_FOLDER'], compressed_filename)
        compressed_img.save(compressed_path)
        
        # Format matriks menjadi string yang rapi untuk ditampilkan
        matrix_display = np.array2string(matrix_data, separator=', ', precision=4)
        
        return compressed_filename, matrix_display

    except Exception as e:
        print(f"Error during compression simulation: {e}")
        return None, None

# --- ROUTES ---

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Cek apakah ada file di request
        if 'file' not in request.files:
            flash('Tidak ada bagian file dalam permintaan.')
            return redirect(request.url)
            
        file = request.files['file']
        
        # Jika user tidak memilih file
        if file.filename == '':
            flash('Silakan pilih file citra terlebih dahulu.')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            original_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(original_path)
            
            # Panggil fungsi pemampatan fraktal
            compressed_filename, matrix_display = fractal_compress_simulate(original_path)
            
            if compressed_filename and matrix_display:
                return redirect(url_for('result', 
                                        original_image=filename, 
                                        compressed_image=compressed_filename,
                                        matrix=matrix_display))
            else:
                flash('Gagal memproses citra. Mohon coba lagi dengan format yang valid.')
                return redirect(request.url)
                
        else:
            flash('Jenis file tidak diizinkan. Hanya PNG, JPG, JPEG.')
            return redirect(request.url)
            
    return render_template('index.html')

@app.route('/result')
def result():
    original_image = request.args.get('original_image')
    compressed_image = request.args.get('compressed_image')
    matrix_data = request.args.get('matrix')
    
    if not all([original_image, compressed_image, matrix_data]):
        flash('Data hasil tidak lengkap.')
        return redirect(url_for('index'))

    # Path untuk ditampilkan di browser
    original_url = url_for('static', filename='uploads/' + original_image)
    compressed_url = url_for('static', filename='uploads/' + compressed_image)
            
    return render_template('result.html', 
                           original_image=original_url,
                           compressed_image=compressed_url,
                           matrix_data=matrix_data)

if __name__ == '__main__':
    # Pastikan mode debug hanya aktif saat pengembangan
    app.run(debug=True)