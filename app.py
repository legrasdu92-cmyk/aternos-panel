from flask import Flask, request, jsonify
from python_aternos import Client, AternosConnect
import os

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Aternos Panel</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Segoe UI', system-ui, sans-serif;
      background: #0f1117;
      color: #e2e8f0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .card {
      background: #1a1d27;
      border: 1px solid #2d3148;
      border-radius: 16px;
      padding: 32px;
      width: 100%;
      max-width: 480px;
      box-shadow: 0 20px 60px rgba(0,0,0,.5);
    }
    .logo { text-align: center; margin-bottom: 28px; }
    .logo h1 { font-size: 1.6rem; font-weight: 700; color: #7c6af7; }
    .logo p  { font-size: .85rem; color: #6b7280; margin-top: 4px; }
    label {
      display: block; font-size: .8rem; font-weight: 600;
      color: #9ca3af; margin-bottom: 6px;
      letter-spacing: .04em; text-transform: uppercase;
    }
    input {
      width: 100%; background: #0f1117; border: 1px solid #2d3148;
      border-radius: 8px; padding: 10px 14px; color: #e2e8f0;
      font-size: .95rem; margin-bottom: 14px; outline: none;
      transition: border-color .2s;
    }
    input:focus { border-color: #7c6af7; }
    .btn {
      width: 100%; padding: 12px; border: none; border-radius: 8px;
      font-size: .95rem; font-weight: 600; cursor: pointer; transition: all .2s;
    }
    .btn-primary { background: #7c6af7; color: #fff; }
    .btn-primary:hover { background: #6a58e0; }
    .btn-primary:disabled { opacity: .5; cursor: not-allowed; }
    .btn-green  { background: #22c55e; color: #fff; }
    .btn-green:hover { background: #16a34a; }
    .btn-red    { background: #ef4444; color: #fff; }
    .btn-red:hover { background: #dc2626; }
    .btn-yellow { background: #f59e0b; color: #111; }
    .btn-yellow:hover { background: #d97706; }
    .btn-ghost  { background: transparent; border: 1px solid #2d3148; color: #9ca3af; }
    .btn-ghost:hover { background: #1e2235; color: #e2e8f0; }
    .actions { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-top: 14px; }
    .server-card {
      background: #0f1117; border: 1px solid #2d3148;
      border-radius: 10px; padding: 16px; margin-bottom: 10px;
      cursor: pointer; transition: border-color .2s;
    }
    .server-card:hover { border-color: #7c6af7; }
    .server-card .addr { font-weight: 600; font-size: .95rem; }
    .server-card .meta { font-size: .8rem; color: #6b7280; margin-top: 4px; }
    .status-badge {
      display: inline-block; padding: 3px 10px; border-radius: 999px;
      font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em;
    }
    .s-online   { background: #14532d; color: #4ade80; }
    .s-offline  { background: #1c1c1c; color: #6b7280; }
    .s-loading  { background: #1e3a5f; color: #60a5fa; }
    .s-starting { background: #422006; color: #fb923c; }
    .info-row {
      display: flex; justify-content: space-between; align-items: center;
      padding: 8px 0; border-bottom: 1px solid #1e2235; font-size: .88rem;
    }
    .info-row:last-child { border-bottom: none; }
    .info-row span:first-child { color: #6b7280; }
    .error   { color: #f87171; background: #2d1515; border: 1px solid #7f1d1d; border-radius: 8px; padding: 10px 14px; margin-top: 12px; font-size: .88rem; }
    .success { color: #4ade80; background: #0f2d1a; border: 1px solid #14532d; border-radius: 8px; padding: 10px 14px; margin-top: 12px; font-size: .88rem; }
    #section-servers, #section-panel { display: none; }
    .back-btn { font-size: .82rem; color: #6b7280; cursor: pointer; margin-bottom: 18px; display: inline-block; }
    .back-btn:hover { color: #e2e8f0; }
    .spinner {
      display: inline-block; width: 14px; height: 14px;
      border: 2px solid rgba(255,255,255,.3); border-top-color: #fff;
      border-radius: 50%; animation: spin .7s linear infinite;
      vertical-align: middle; margin-right: 6px;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
  </style>
</head>
<body>
<div class="card">

  <div id="section-login">
    <div class="logo">
      <h1>&#9935; Aternos Panel</h1>
      <p>Gère ton serveur depuis le navigateur</p>
    </div>
    <label>Nom d'utilisateur</label>
    <input id="inp-user" type="text" placeholder="MonPseudo" autocomplete="username"/>
    <label>Mot de passe</label>
    <input id="inp-pass" type="password" placeholder="••••••••" autocomplete="current-password"/>
    <button class="btn btn-primary" id="btn-login" onclick="doLogin()">Se connecter</button>
    <div id="login-msg"></div>
  </div>

  <div id="section-servers">
    <span class="back-btn" onclick="goBack('login')">← Déconnexion</span>
    <div class="logo">
      <h1>Mes serveurs</h1>
      <p>Sélectionne un serveur</p>
    </div>
    <div id="server-list"></div>
    <div id="servers-msg"></div>
  </div>

  <div id="section-panel">
    <span class="back-btn" onclick="goBack('servers')">← Retour</span>
    <div id="panel-addr" style="font-size:1.15rem;font-weight:700;margin-bottom:4px;"></div>
    <div id="panel-software" style="font-size:.82rem;color:#6b7280;margin-bottom:18px;"></div>
    <div id="panel-info"></div>
    <div class="actions" style="margin-top:20px;">
      <button class="btn btn-green"  onclick="doAction('start')">&#9654; Start</button>
      <button class="btn btn-red"    onclick="doAction('stop')">&#9632; Stop</button>
      <button class="btn btn-yellow" onclick="doAction('restart')">&#8634; Restart</button>
    </div>
    <div style="margin-top:10px;">
      <button class="btn btn-ghost" onclick="refreshStatus()">Actualiser</button>
    </div>
    <div id="panel-msg"></div>
  </div>

</div>
<script>
  let SESSION = null, SERVERS = [], SELECTED = 0;

  function show(s) {
    ['login','servers','panel'].forEach(x =>
      document.getElementById('section-'+x).style.display = 'none');
    document.getElementById('section-'+s).style.display = 'block';
  }
  function goBack(s) { if(s==='login'){SESSION=null;SERVERS=[];} show(s); }
  function msg(id, text, type='error') {
    document.getElementById(id).innerHTML = text ? '<div class="'+type+'">'+text+'</div>' : '';
  }
  function statusBadge(s) {
    const map = {
      online:['s-online','● En ligne'], offline:['s-offline','○ Hors ligne'],
      starting:['s-starting','◌ Démarrage...'], loading:['s-loading','◌ Chargement...'],
      stopping:['s-loading','◌ Arrêt...']
    };
    const [cls,label] = map[s]||['s-offline',s];
    return '<span class="status-badge '+cls+'">'+label+'</span>';
  }

  async function doLogin() {
    const user = document.getElementById('inp-user').value.trim();
    const pass = document.getElementById('inp-pass').value.trim();
    if(!user||!pass){msg('login-msg','Remplis les deux champs.');return;}
    const btn = document.getElementById('btn-login');
    btn.disabled=true; btn.innerHTML='<span class="spinner"></span> Connexion...';
    msg('login-msg','');
    try {
      const r = await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:user,password:pass})});
      const d = await r.json();
      if(!r.ok){msg('login-msg',d.error||'Erreur de connexion');return;}
      SESSION=d.session; SERVERS=d.servers; renderServers(); show('servers');
    } catch(e){msg('login-msg','Impossible de contacter le serveur.');}
    finally{btn.disabled=false;btn.textContent='Se connecter';}
  }

  function renderServers() {
    document.getElementById('server-list').innerHTML = SERVERS.map((s,i)=>
      '<div class="server-card" onclick="selectServer('+i+')"><div class="addr">'+s.address+'</div><div class="meta">'+s.software+' '+s.version+' &nbsp;·&nbsp; '+statusBadge(s.status)+'</div></div>'
    ).join('');
  }

  function selectServer(i) {
    SELECTED=i; const s=SERVERS[i];
    document.getElementById('panel-addr').textContent=s.address;
    document.getElementById('panel-software').textContent=s.software+' '+s.version;
    renderPanelInfo({status:s.status,address:s.address,players:'?',maxplayers:'?'});
    show('panel'); refreshStatus();
  }

  function renderPanelInfo(d) {
    document.getElementById('panel-info').innerHTML=
      '<div class="info-row"><span>Statut</span><span>'+statusBadge(d.status)+'</span></div>'+
      '<div class="info-row"><span>Adresse</span><span>'+d.address+'</span></div>'+
      '<div class="info-row"><span>Joueurs</span><span>'+d.players+' / '+d.maxplayers+'</span></div>';
  }

  async function refreshStatus() {
    try {
      const r=await fetch('/api/status',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session:SESSION,server_id:SELECTED})});
      const d=await r.json(); if(r.ok) renderPanelInfo(d);
    } catch(e){}
  }

  async function doAction(action) {
    msg('panel-msg','');
    const labels={start:'Démarrage...',stop:'Arrêt...',restart:'Redémarrage...'};
    msg('panel-msg','<span class="spinner"></span>'+labels[action],'success');
    try {
      const r=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session:SESSION,server_id:SELECTED,action})});
      const d=await r.json();
      if(!r.ok){msg('panel-msg',d.error);return;}
      msg('panel-msg','Commande envoyée ! Statut : '+d.status,'success');
      setTimeout(refreshStatus,3000);
    } catch(e){msg('panel-msg','Erreur réseau.');}
  }

  document.addEventListener('keydown',e=>{
    if(e.key==='Enter' && document.getElementById('section-login').style.display!=='none') doLogin();
  });
  show('login');
</script>
</body>
</html>"""


@app.route('/')
def index():
    return HTML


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
        cookie_val = aternos.atconnect.atsession
        return jsonify({'servers': server_list, 'session': cookie_val})
    except Exception as e:
        return jsonify({'error': str(e)}), 401


@app.route('/api/action', methods=['POST'])
def action():
    data = request.json
    session   = data.get('session')
    server_id = data.get('server_id', 0)
    act       = data.get('action')
    if not session:
        return jsonify({'error': 'Session manquante'}), 400
    try:
        aternos = Client.from_session(session)
        servers = aternos.list_servers()
        serv = servers[server_id]
        if act == 'start':    serv.start()
        elif act == 'stop':   serv.stop()
        elif act == 'restart':serv.restart()
        else: return jsonify({'error': 'Action inconnue'}), 400
        return jsonify({'ok': True, 'status': serv.status})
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
        serv = servers[server_id]
        return jsonify({
            'status': serv.status, 'address': serv.address,
            'players': serv.players_count, 'maxplayers': serv.maxplayers,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"Aternos Panel demarré sur http://localhost:{port}")
    app.run(debug=False, host='0.0.0.0', port=port)
