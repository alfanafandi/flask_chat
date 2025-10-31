from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from datetime import datetime
from database import init_db, simpan_pesan, ambil_pesan
import socket

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chatkayu123'
socketio = SocketIO(app, cors_allowed_origins="*")

# daftar user aktif: {sid: nama}
users = {}

@app.route('/')
def index():
    return render_template('chat.html')

@app.route('/pesan')
def pesan():
    data = ambil_pesan()
    return jsonify(data)

# user baru masuk
@socketio.on('join')
def handle_join(data):
    nama = data['nama']
    users[request.sid] = nama
    print(f"{nama} bergabung")

    emit('message', {'nama': 'Server', 'teks': f"{nama} bergabung ke chat", 'waktu': datetime.now().isoformat()}, broadcast=True)
    update_user_list()

# user kirim pesan (grup atau private)
@socketio.on('pesan')
def handle_pesan(data):
    nama = data.get('nama')
    teks = data.get('teks')
    target = data.get('target', 'all')
    waktu = datetime.now().isoformat()

    simpan_pesan(nama, teks, target)

    if target == 'all':
        emit('message', {'nama': nama, 'teks': teks, 'waktu': waktu, 'target': 'all'}, broadcast=True)
    else:
        # kirim ke target dan ke pengirim
        for sid, nama_user in users.items():
            if nama_user in [target, nama]:
                emit('message', {'nama': nama, 'teks': teks, 'waktu': waktu, 'target': target}, to=sid, include_self=True)



# user keluar
@socketio.on('disconnect')
def handle_disconnect():
    nama = users.get(request.sid)
    if nama:
        print(f"{nama} keluar")
        users.pop(request.sid)
        emit('message', {'nama': 'Server', 'teks': f"{nama} keluar dari chat", 'waktu': datetime.now().isoformat()}, broadcast=True)
        update_user_list()

def update_user_list():
    emit('user_list', list(users.values()), broadcast=True)

if __name__ == '__main__':
    init_db()
    hostname = socket.gethostname()
    ip_local = socket.gethostbyname(hostname)
    print(f"🌐 Server berjalan di:")
    print(f"💻 Laptop: http://127.0.0.1:5000")
    print(f"📱 Jaringan lokal: http://{ip_local}:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
