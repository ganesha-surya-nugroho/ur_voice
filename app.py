# =============================================================================
# SECTION 1: IMPORTS
# =============================================================================
from flask import Flask, render_template, url_for, flash, redirect, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, current_user, logout_user, login_required
from flask_socketio import SocketIO, emit, join_room, leave_room
import os
import uuid
from dotenv import load_dotenv # PERUBAHAN: Import library dotenv

# PERUBAHAN: Panggil load_dotenv() di awal untuk memuat file .env
load_dotenv()

# =============================================================================
# SECTION 2: INISIALISASI APLIKASI DAN KONFIGURASI
# =============================================================================
app = Flask(__name__)

# Konfigurasi diambil dari Environment Variables (dibaca dari .env di lokal, dari cPanel di produksi)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# =============================================================================
# SECTION 3: KONFIGURASI PROYEK (TANPA MODEL AI)
# =============================================================================
rooms = {}

# =============================================================================
# SECTION 4: MODEL DATABASE DAN MANAJEMEN PENGGUNA
# =============================================================================
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# =============================================================================
# SECTION 5: ROUTE UNTUK HALAMAN WEB (VIEWS)
# =============================================================================
# --- Rute Utama & Otentikasi ---
@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('login.html', title='Login')

# ... (Semua rute Anda dari sini sampai ke bawah tetap sama persis) ...
@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            flash('Username sudah digunakan.', 'danger')
            return redirect(url_for('register'))
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(username=username, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Akun berhasil dibuat! Silakan login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register')

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=True)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Login gagal. Periksa username dan password.', 'danger')
    return render_template('login.html', title='Login')

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Rute Fitur Aplikasi ---
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template('dashboard.html', title='Dashboard')

@app.route("/profile")
@login_required
def profile():
    return render_template('profile.html', title='Profile')

@app.route("/translator")
@login_required
def translator():
    return render_template('translator.html', title='Bisindo Translator')


# --- Rute untuk Fitur Bisindo Meet ---
@app.route('/meet_lobby')
@login_required
def meet_lobby():
    return render_template('meet_lobby.html')

@app.route('/meet/join', methods=['POST'])
@login_required
def meet_join():
    room_id = request.form.get('room_id')
    return redirect(url_for('meet', room_id=room_id)) if room_id else redirect(url_for('meet_lobby'))

@app.route('/meet/create')
@login_required
def meet_create():
    room_id = str(uuid.uuid4())[:8]
    return redirect(url_for('meet', room_id=room_id))

@app.route('/meet/<room_id>')
@login_required
def meet(room_id):
    return render_template('meet.html', room_id=room_id)

# =============================================================================
# SECTION 6: KOMUNIKASI REAL-TIME DENGAN SOCKET.IO (HANYA UNTUK BISINDO MEET)
# =============================================================================
@socketio.on('join_room')
def handle_join_room(data):
    room, sid = data['room'], request.sid
    join_room(room)
    if room not in rooms:
        rooms[room] = []
    rooms[room].append(sid)
    emit('user_joined', {'sid': sid}, room=room, skip_sid=sid)

@socketio.on('signal')
def handle_signal(data):
    room = data.get('room')
    if room:
        emit('signal', {'sid': request.sid, 'signal_data': data.get('signal_data')}, room=room, skip_sid=request.sid)

@socketio.on('prediction_text')
def handle_prediction_text(data):
    room = data.get('room')
    if room:
        emit('new_prediction', {'sid': request.sid, 'text': data.get('text')}, room=room, skip_sid=request.sid)

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    for room, sids in list(rooms.items()):
        if sid in sids:
            sids.remove(sid)
            emit('user_left', {'sid': sid}, room=room)
            if not sids:
                del rooms[room]
            break


@app.route("/3d_translator")
@login_required
def stt_3d_translator():
    return render_template('3d_bisindo.html', title='Bisindo STT 3D')

@app.route("/quick_voice")
@login_required
def quick_voice():
    return render_template('quick_voice.html', title='Quick Voice')

# =============================================================================
# SECTION 7: MENJALANKAN APLIKASI
# =============================================================================
if __name__ == '__main__':
    # PERUBAHAN: Kembalikan db.create_all() hanya untuk kemudahan development lokal
    with app.app_context():
        db.create_all()
    # Jalankan dengan debug=True untuk development lokal
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)

