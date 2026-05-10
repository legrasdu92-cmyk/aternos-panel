from flask import Flask, request, jsonify, send_from_directory
from python_aternos import Client, AternosConnect
import os

app = Flask(__name__, static_folder='static')

# ── Routes frontend ──────────────────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

# ── API ──────────────────────────────────────────────────────────────────────

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    if not username or not password:
        return jsonify({'error': 'Identifiants manquants'}), 400
    try:
        aternos = Client.from_credentials(username, password)
        servers = aternos.list_servers()
        server_list = [
            {'id': i, 'address': s.address, 'software': s.software,
             'version': s.version, 'status': s.status}
            for i, s in enumerate(servers)
        ]
        # On stocke la session côté client (cookie Aternos)
        session_cookie = AternosConnect.SESSION_COOKIE  # nom du cookie
        cookie_val = aternos.atconnect.atsession
        return jsonify({'servers': server_list, 'session': cookie_val})
    except Exception as e:
        return jsonify({'error': str(e)}), 401


@app.route('/api/action', methods=['POST'])
def action():
    data = request.json
    session   = data.get('session')
    server_id = data.get('server_id', 0)
    act       = data.get('action')   # start | stop | restart

    if not session:
        return jsonify({'error': 'Session manquante'}), 400
    try:
        aternos = Client.from_session(session)
        servers = aternos.list_servers()
        serv    = servers[server_id]
        if act == 'start':
            serv.start()
        elif act == 'stop':
            serv.stop()
        elif act == 'restart':
            serv.restart()
        else:
            return jsonify({'error': 'Action inconnue'}), 400

        status = serv.status
        return jsonify({'ok': True, 'status': status})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/status', methods=['POST'])
def status():
    data      = request.json
    session   = data.get('session')
    server_id = data.get('server_id', 0)
    try:
        aternos = Client.from_session(session)
        servers = aternos.list_servers()
        serv    = servers[server_id]
        return jsonify({
            'status':  serv.status,
            'address': serv.address,
            'players': serv.players_count,
            'maxplayers': serv.maxplayers,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀  Aternos Panel → http://localhost:{port}")
    app.run(debug=False, host='0.0.0.0', port=port)
