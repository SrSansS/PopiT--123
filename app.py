import os
import json
from flask import Flask, render_template_string, request, send_file, jsonify, session, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(24).hex())

# --- CONFIGURACIÓN ---
MUSIC_FOLDER = 'music'
COVERS_FOLDER = 'covers'
PROFILES_FOLDER = 'profiles'
PLAYLISTS_FILE = 'playlists.json'
METADATA_FILE = 'metadata.json'
USERS_FILE = 'users.json'
FAVICON_FILE = 'icono.png'

for folder in [MUSIC_FOLDER, COVERS_FOLDER, PROFILES_FOLDER]:
    os.makedirs(folder, exist_ok=True)

def load_json(filepath, default_type):
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return default_type
    return default_type

def save_json(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- BLOQUE HTML - PopiT! ---
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>PopiT! - Beats & Vibes</title>
    <style>
        :root {
            --bg-color: #050807; 
            --surface-color: rgba(14, 22, 19, 0.75); 
            --primary-color: #00ffa3;
            --primary-glow: #00ffa359; 
            --text-color: #f0fdf4;
            --text-secondary: #a7f3d0; 
            --border-color: rgba(255, 255, 255, 0.1); 
            --hover-color: rgba(255, 255, 255, 0.08);
            --danger-color: #ff4757; 
            --heart-color: #ff2a5f;
            --sidebar-width: 320px;
        }

        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: rgba(0,0,0,0.2); border-radius: 4px; }
        ::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: var(--primary-color); }

        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        
        body { 
            background: radial-gradient(circle at top left, var(--bg-color), #000000);
            color: var(--text-color); 
            min-height: 100vh; 
            display: flex; 
            flex-direction: column; 
            overflow-x: hidden;
            transition: background 0.5s ease;
        }

        /* HEADER */
        header { 
            background: var(--surface-color); 
            backdrop-filter: blur(15px);
            -webkit-backdrop-filter: blur(15px);
            padding: 12px 25px; 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
            border-bottom: 1px solid var(--border-color); 
            box-shadow: 0 4px 30px rgba(0,0,0,0.5); 
            z-index: 100;
        }
        
        .logo-container { display: flex; align-items: center; gap: 15px; }
        #sidebarToggle { display: none; background: transparent; border: 1px solid var(--border-color); color: var(--text-color); font-size: 1.2rem; padding: 5px 10px; border-radius: 6px; cursor: pointer; transition: 0.2s;}
        #sidebarToggle:hover { background: var(--primary-color); color: #000; }
        
        h1 { font-size: 1.6rem; color: var(--primary-color); text-shadow: 0 0 12px var(--primary-glow); letter-spacing: 1px; display: flex; align-items: center; gap: 10px;}
        .app-logo { width: 34px; height: 34px; object-fit: cover; border-radius: 8px; border: 1px solid var(--primary-color); box-shadow: 0 0 8px var(--primary-glow); }
        
        .header-actions { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
        
        .user-profile-mini { display: flex; align-items: center; gap: 8px; cursor: pointer; padding: 5px 12px; border-radius: 30px; background: var(--hover-color); border: 1px solid var(--border-color); transition: 0.2s; }
        .user-profile-mini:hover { background: rgba(255,255,255,0.1); border-color: var(--primary-color); }
        .avatar-mini { width: 30px; height: 30px; border-radius: 50%; object-fit: cover; border: 2px solid var(--primary-color); }
        
        .btn { background: var(--primary-color); color: #000; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 700; cursor: pointer; transition: 0.2s; text-transform: uppercase; font-size: 0.8rem; letter-spacing: 0.5px; white-space: nowrap; }
        .btn:hover { box-shadow: 0 0 15px var(--primary-glow); transform: translateY(-2px); filter: brightness(1.1); }
        .btn-outline { background: transparent; border: 2px solid var(--primary-color); color: var(--primary-color); }
        .btn-outline:hover { background: var(--primary-color); color: #000; }
        .btn-danger { background: transparent; border: 2px solid var(--danger-color); color: var(--danger-color); }
        .btn-danger:hover { background: var(--danger-color); color: #fff; }
        
        /* CONTENEDOR PRINCIPAL Y SIDEBAR */
        .container { flex: 1; display: flex; max-width: 1500px; margin: 0 auto; width: 100%; padding: 20px; gap: 20px; position: relative;}
        
        .sidebar { 
            background: var(--surface-color); 
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-color); 
            border-radius: 16px; 
            padding: 18px; 
            display: flex; 
            flex-direction: column; 
            height: calc(100vh - 110px); 
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            width: var(--sidebar-width);
            flex-shrink: 0;
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .main-content { 
            background: var(--surface-color); 
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-color); 
            border-radius: 16px; 
            padding: 20px; 
            display: flex; 
            flex-direction: column; 
            height: calc(100vh - 110px); 
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            flex: 1; 
            overflow: hidden; 
        }
        
        .tabs { display: flex; gap: 6px; margin-bottom: 12px; border-bottom: 1px solid var(--border-color); padding-bottom: 8px; overflow-x: auto; }
        .tab-btn { background: transparent; border: 1px solid transparent; color: #aaa; font-weight: 600; cursor: pointer; padding: 6px 10px; border-radius: 8px; transition: 0.2s; font-size: 0.8rem; white-space: nowrap; }
        .tab-btn:hover, .tab-btn.active { color: var(--text-color); background: var(--hover-color); }
        .tab-btn.active { border-color: var(--primary-color); color: var(--primary-color); }
        
        .search-box { width: 100%; padding: 10px 14px; margin-bottom: 12px; background: rgba(0,0,0,0.3); border: 1px solid var(--border-color); border-radius: 8px; color: #fff; outline: none; transition: 0.2s; }
        .search-box:focus { border-color: var(--primary-color); box-shadow: 0 0 10px var(--primary-glow); }
        
        .section-view { display: none; flex: 1; overflow-y: auto; padding-right: 4px; }
        .section-view.active { display: block; }
        
        .item-row { padding: 12px 14px; margin-bottom: 6px; background: rgba(0,0,0,0.2); border-radius: 10px; cursor: pointer; transition: 0.2s; display: flex; justify-content: space-between; align-items: center; border: 1px solid transparent; }
        .item-row:hover { background: var(--hover-color); border-color: var(--border-color); transform: translateX(4px); }
        .item-row.active { border-left: 4px solid var(--primary-color); background: var(--primary-glow); }
        .item-title { display: flex; align-items: center; gap: 10px; font-weight: 500; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: 0.9rem;}
        
        /* PLAYER */
        .player-container { display: flex; flex-direction: column; align-items: center; gap: 15px; width: 100%; margin-bottom: 15px; flex-shrink: 0; }
        .cover-wrapper { position: relative; width: 160px; height: 160px; }
        .cover-img { width: 100%; height: 100%; border-radius: 18px; object-fit: cover; background: rgba(0,0,0,0.5); border: 2px solid var(--border-color); box-shadow: 0 10px 25px rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; font-size: 3rem; transition: all 0.4s ease; }
        .cover-img.playing { border-color: var(--primary-color); box-shadow: 0 0 25px var(--primary-glow); transform: scale(1.03); }
        
        .visualizer-canvas { position: absolute; bottom: 10px; left: 50%; transform: translateX(-50%); width: 85%; height: 40px; border-radius: 6px; pointer-events: none; opacity: 0; transition: 0.3s; }
        .cover-img.playing + .visualizer-canvas { opacity: 0.9; }

        .track-info { text-align: center; width: 100%; }
        .now-playing { font-size: 1.3rem; font-weight: 800; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; max-width: 90%; margin: 0 auto;}
        .artist-playing { color: var(--text-secondary); font-size: 0.95rem; margin-top: 4px; }
        
        .controls-wrapper { width: 100%; max-width: 700px; display: flex; flex-direction: column; gap: 12px; background: rgba(0,0,0,0.25); padding: 15px 20px; border-radius: 14px; border: 1px solid var(--border-color); }
        .progress-container { display: flex; align-items: center; gap: 15px; font-size: 0.8rem; color: var(--text-secondary); font-family: monospace;}
        input[type=range] { flex: 1; accent-color: var(--primary-color); cursor: pointer; height: 6px; background: rgba(255,255,255,0.1); border-radius: 5px; outline: none; -webkit-appearance: none; }
        input[type=range]::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: var(--primary-color); box-shadow: 0 0 8px var(--primary-glow); }

        .player-buttons { display: flex; justify-content: space-between; align-items: center; gap: 10px; width: 100%; }
        .main-controls { display: flex; gap: 15px; align-items: center; justify-content: center; }
        .side-controls { display: flex; gap: 10px; align-items: center; justify-content: center; }
        
        .control-btn { background: rgba(0,0,0,0.3); border: 1px solid var(--border-color); color: var(--text-color); width: 42px; height: 42px; border-radius: 50%; font-size: 1.1rem; cursor: pointer; transition: 0.2s; display: flex; justify-content: center; align-items: center; }
        .control-btn:hover { background: var(--primary-color); color: #000; transform: scale(1.1); box-shadow: 0 0 12px var(--primary-glow); border-color: transparent;}
        .control-btn.active-state { background: var(--primary-color); color: #000; box-shadow: 0 0 12px var(--primary-glow); }
        
        .action-btn { background: transparent; border: none; font-size: 1.4rem; cursor: pointer; color: #666; transition: 0.2s; }
        .action-btn:hover { color: #fff; transform: scale(1.15); }
        .action-btn.liked { color: var(--heart-color); text-shadow: 0 0 12px var(--heart-color); }
        
        /* MINI VENTANA EMERGENTE DE VOLUMEN */
        .volume-container { position: relative; display: flex; align-items: center; }
        .volume-popup {
            position: absolute;
            bottom: 140%;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(14, 22, 19, 0.95);
            backdrop-filter: blur(10px);
            padding: 10px 12px;
            border-radius: 8px;
            border: 1px solid var(--border-color);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
            z-index: 100;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .volume-popup.hidden {
            display: none;
        }
        .volume-popup input[type=range] {
            width: 90px;
            cursor: pointer;
        }
        
        .extra-tools { display: flex; justify-content: center; gap: 10px; font-size: 0.8rem; flex-wrap: wrap; }
        .tool-pill { background: rgba(0,0,0,0.3); border: 1px solid var(--border-color); padding: 5px 12px; border-radius: 20px; cursor: pointer; color: var(--text-secondary); transition: 0.2s; font-weight: 600;}
        .tool-pill:hover, .tool-pill.active { background: var(--primary-color); color: #000; border-color: transparent;}

        .lyrics-section { flex: 1; background: rgba(0,0,0,0.2); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px; overflow-y: auto; text-align: center; font-size: 1.1rem; line-height: 2; color: var(--text-secondary); scroll-behavior: smooth; }
        .lyric-line { transition: 0.3s; opacity: 0.5; padding: 4px 0; border-radius: 6px;}
        .lyric-line:hover { opacity: 1; cursor: pointer; background: rgba(255,255,255,0.05); }
        .lyric-line.active { opacity: 1; color: var(--primary-color); font-size: 1.35rem; font-weight: bold; text-shadow: 0 0 12px var(--primary-glow); transform: scale(1.02); }
        
        /* MODALES Y UTILIDADES */
        .modal-overlay { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.85); backdrop-filter: blur(5px); z-index: 2000; justify-content: center; align-items: center; }
        .modal-box { background: var(--bg-color); padding: 30px; border-radius: 18px; width: 420px; border: 1px solid var(--border-color); max-width: 90%; box-shadow: 0 15px 40px rgba(0,0,0,0.6); position: relative;}
        .modal-box h3 { color: var(--primary-color); margin-bottom: 15px; text-align: center; font-size: 1.4rem; text-shadow: 0 0 10px var(--primary-glow);}
        .modal-box input:not([type="color"]), .modal-box textarea, .modal-box select { width: 100%; padding: 10px 12px; margin: 8px 0; background: rgba(0,0,0,0.4); border: 1px solid var(--border-color); color: #fff; border-radius: 8px; outline: none; transition: 0.2s;}
        .modal-box input:focus, .modal-box select:focus, .modal-box textarea:focus { border-color: var(--primary-color); }
        
        #contextMenu { display: none; position: absolute; background: rgba(10, 15, 12, 0.98); border: 1px solid var(--border-color); border-radius: 10px; z-index: 1000; width: 210px; box-shadow: 0 15px 35px rgba(0,0,0,0.8); padding: 4px;}
        .menu-item { padding: 10px 14px; cursor: pointer; font-size: 0.85rem; border-radius: 5px; display: flex; gap: 8px; align-items: center;}
        .menu-item:hover { background: var(--primary-color); color: #000; font-weight: bold; }
        
        .toast-container { position: fixed; bottom: 25px; right: 25px; display: flex; flex-direction: column; gap: 10px; z-index: 3000; }
        .toast { background: var(--surface-color); color: var(--text-color); padding: 12px 20px; border-radius: 8px; font-weight: bold; border-left: 4px solid var(--primary-color); box-shadow: 0 8px 25px rgba(0,0,0,0.5); display: flex; align-items: center; gap: 10px; }

        body.low-performance * { box-shadow: none !important; text-shadow: none !important; backdrop-filter: none !important; }
        
        /* RESPONSIVE MÓVIL */
        @media (max-width: 900px) { 
            header { padding: 10px 15px; }
            #sidebarToggle { display: block; }
            .container { padding: 10px; display: block; }
            .sidebar { 
                position: fixed; top: 0; left: -100%; height: 100%; width: 85%; max-width: 350px; 
                z-index: 1500; border-radius: 0; padding-top: 60px; box-shadow: 5px 0 25px rgba(0,0,0,0.8);
            }
            .sidebar.open { left: 0; }
            .main-content { height: calc(100vh - 80px); width: 100%; }
            .controls-wrapper { padding: 12px; }
            .cover-wrapper { width: 120px; height: 120px; }
            .player-buttons { flex-wrap: wrap; justify-content: center; }
        }
    </style>
</head>
<body>
    <header>
        <div class="logo-container">
            <button id="sidebarToggle" onclick="toggleSidebar()">☰</button>
            <h1><img src="/icono.png" class="app-logo" alt="Icono" onerror="this.style.display='none'">PopiT!</h1>
        </div>
        <div class="header-actions">
            {% if session.get('username') %}
                <button class="btn" onclick="openModal('uploadModal')">➕ Subir</button>
                <button class="btn btn-outline" onclick="openModal('playlistModal')" title="Nueva Playlist">📁</button>
                <button class="control-btn" style="width:36px; height:36px;" onclick="openModal('settingsModal')" title="Ajustes">⚙️</button>
                <div class="user-profile-mini" onclick="openModal('profileModal')">
                    {% if current_user.get('avatar') %}
                        <img src="/profiles/{{ current_user['avatar'] }}" class="avatar-mini">
                    {% else %}
                        <div class="avatar-mini" style="background: var(--primary-color); display: flex; align-items: center; justify-content: center; color: #000; font-weight: bold;">{{ current_user['display_name'][0]|upper }}</div>
                    {% endif %}
                </div>
            {% else %}
                <button class="btn btn-outline" onclick="openModal('loginModal')">Ingresar</button>
                <button class="btn" onclick="openModal('registerModal')">Registrarse</button>
            {% endif %}
        </div>
    </header>

    <div class="container">
        <!-- BARRA LATERAL -->
        <div class="sidebar" id="sidebar">
            <div class="tabs">
                <button class="tab-btn active" onclick="switchTab('songs')">🎵 Pistas</button>
                <button class="tab-btn" onclick="switchTab('playlists')">📁 Listas</button>
                <button class="tab-btn" onclick="switchTab('queue')">⏳ Cola</button>
                {% if session.get('username') %}
                <button class="tab-btn" onclick="switchTab('favorites')">❤️ Favs</button>
                {% endif %}
            </div>
            <input type="text" id="searchBox" class="search-box" placeholder="🔍 Buscar pista o artista..." oninput="filterItems()">

            <div id="songsView" class="section-view active">
                <ul id="songList" style="list-style: none;">
                    {% for song in songs %}
                    <li class="item-row song-row" data-name="{{ song | lower }}" data-raw="{{ song }}" onclick="playSong(this.dataset.raw, this)" {% if session.get('username') %}oncontextmenu="openContextMenu(event, 'song', this.dataset.raw)"{% endif %}>
                        <div class="item-title">🎧 {{ song }}</div>
                        {% if session.get('username') and song in current_user.get('liked_songs', []) %}
                        <span style="color: var(--heart-color);">❤️</span>
                        {% endif %}
                    </li>
                    {% endfor %}
                </ul>
            </div>

            <div id="playlistsView" class="section-view">
                <ul id="playlistList" style="list-style: none;">
                    {% for pl in playlists %}
                    <li class="item-row pl-row" onclick="loadPlaylist('{{ pl }}')" {% if session.get('username') %}oncontextmenu="openContextMenu(event, 'playlist', '{{ pl }}')"{% endif %}>
                        <div class="item-title">📁 {{ pl }}</div>
                    </li>
                    {% endfor %}
                </ul>
            </div>

            <div id="queueView" class="section-view">
                <ul id="queueList" style="list-style: none;"><div style="text-align: center; color: #888; margin-top: 20px;">Cola vacía.</div></ul>
            </div>
            
            {% if session.get('username') %}
            <div id="favoritesView" class="section-view">
                <ul id="favoritesList" style="list-style: none;">
                    {% for song in current_user.get('liked_songs', []) %}
                        {% if song in songs %}
                        <li class="item-row fav-row" onclick="playSong('{{ song }}', this)" oncontextmenu="openContextMenu(event, 'song', '{{ song }}')">
                            <div class="item-title">❤️ {{ song }}</div>
                        </li>
                        {% endif %}
                    {% endfor %}
                </ul>
            </div>
            {% endif %}
        </div>

        <!-- REPRODUCTOR PRINCIPAL -->
        <div class="main-content">
            <div class="player-container">
                <div class="cover-wrapper">
                    <div id="coverBox" class="cover-img">💿</div>
                    <canvas id="visualizerCanvas" class="visualizer-canvas"></canvas>
                </div>
                <div class="track-info">
                    <div id="nowPlaying" class="now-playing">Esperando el beat...</div>
                    <div id="artistPlaying" class="artist-playing">---</div>
                </div>
                
                <div class="controls-wrapper">
                    <div class="progress-container">
                        <span id="currentTime" style="min-width: 40px; text-align: right;">0:00</span>
                        <input type="range" id="progressBar" value="0" step="0.1" min="0">
                        <span id="durationTime" style="min-width: 40px;">-0:00</span>
                    </div>
                    
                    <div class="player-buttons">
                        <div class="side-controls">
                            {% if session.get('username') %}
                            <button id="likeBtn" class="action-btn" onclick="toggleLike()" title="Favorito (F)">🤍</button>
                            {% endif %}
                        </div>
                        
                        <div class="main-controls">
                            <button class="control-btn" onclick="prevSong()" title="Anterior (Flecha Izq)">⏮</button>
                            <button class="control-btn" id="playPauseBtn" onclick="togglePlayPause()" style="width: 55px; height: 55px; font-size: 1.8rem;" title="Play/Pause (Espacio)">▶</button>
                            <button class="control-btn" onclick="nextSong()" title="Siguiente (Flecha Der)">⏭</button>
                        </div>
                        
                        <div class="side-controls">
                            <!-- NUEVO: Volumen en mini ventana emergente -->
                            <div class="volume-container">
                                <button class="control-btn" id="volumeToggleBtn" style="width: 36px; height: 36px; font-size: 0.9rem;" title="Volumen">🔊</button>
                                <div id="volumePopup" class="volume-popup hidden">
                                    <input type="range" id="volumeSlider" min="0" max="1" step="0.05" value="1" title="Volumen (Flechas Arr/Aba)">
                                </div>
                            </div>
                            <button class="control-btn" id="loopBtn" onclick="toggleLoop()" style="width: 36px; height: 36px; font-size: 0.9rem;" title="Bucle (L)">🔁</button>
                            <button class="control-btn" id="shuffleBtn" onclick="toggleShuffle()" style="width: 36px; height: 36px; font-size: 0.9rem;" title="Aleatorio (S)">🔀</button>
                        </div>
                    </div>

                    <div class="extra-tools">
                        <span class="tool-pill" id="bassBtn" onclick="toggleBassBoost()">🔊 Bass Boost OFF</span>
                        <span class="tool-pill" id="eqBtn" onclick="openModal('eqModal')">🎛️ Ecualizador</span>
                        <button class="tool-pill" id="speedBtn" onclick="cycleSpeed()">1.0x</button>
                    </div>
                </div>
                <audio id="audioPlayer" preload="metadata" crossorigin="anonymous" onended="handleEnded()"></audio>
            </div>

            <div class="lyrics-section" id="lyricsContent">
                La letra sincronizada aparecerá aquí.<br><br>
                <span style="color: #666; font-size: 0.9rem;">(Click derecho en pista > Editar Metadatos para añadir LRC).</span>
            </div>
        </div>
    </div>

    <div id="toastContainer" class="toast-container"></div>

    <!-- MENÚ CONTEXTUAL -->
    <div id="contextMenu">
        <div class="menu-item" onclick="ctxPlay()">▶ Reproducir Ahora</div>
        <div class="menu-item" onclick="ctxAddToQueue()">➕ Añadir a la Cola</div>
        <div class="menu-item" id="ctxAddPl" onclick="ctxAddToPl()">📁 Añadir a Playlist</div>
        <div class="menu-item" id="ctxEditBtn" onclick="ctxEdit()">✏️ Editar Metadatos</div>
        <div class="menu-item" id="ctxDownload" onclick="ctxDownloadFile()">📥 Descargar Pista</div>
        <div style="height: 1px; background: rgba(255,255,255,0.1); margin: 4px 0;"></div>
        <div class="menu-item" onclick="ctxDelete()" style="color: var(--danger-color);">🗑️ Eliminar</div>
    </div>

    <!-- MODALES COMPLETOS AÑADIDOS -->
    <!-- Ajustes -->
    <div class="modal-overlay" id="settingsModal">
        <div class="modal-box">
            <h3>Ajustes e Interfaz</h3>
            <label style="margin-top: 10px; display: block; font-weight: bold; color: var(--primary-color);">Temas Rápidos:</label>
            <div style="display:flex; gap: 8px; margin-bottom: 15px; flex-wrap: wrap;">
                <button class="btn btn-outline" style="font-size: 0.7rem;" onclick="applyTheme('#00ffa3', '#050807')">Neon Matrix</button>
                <button class="btn btn-outline" style="font-size: 0.7rem; border-color: #ff2a5f; color: #ff2a5f;" onclick="applyTheme('#ff2a5f', '#100004')">Energía Maldita</button>
                <button class="btn btn-outline" style="font-size: 0.7rem; border-color: #00d2ff; color: #00d2ff;" onclick="applyTheme('#00d2ff', '#000f14')">Cyberpunk</button>
                <button class="btn btn-outline" style="font-size: 0.7rem; border-color: #ff66b2; color: #ff66b2;" onclick="applyTheme('#ff66b2', '#0d1a11')">Derby Race</button>
            </div>
            <div style="display: flex; gap: 15px;">
                <div style="flex: 1;">
                    <label>Color Principal:</label>
                    <input type="color" id="setPrimaryColor" style="height: 40px; width: 100%; border:none; padding:0; background:none;">
                </div>
                <div style="flex: 1;">
                    <label>Color Fondo:</label>
                    <input type="color" id="setBgColor" style="height: 40px; width: 100%; border:none; padding:0; background:none;">
                </div>
            </div>
            <label style="margin-top: 15px;">Rendimiento (Visualizador/Efectos):</label>
            <select id="setPerformance">
                <option value="high">Alto Rendimiento (Suave)</option>
                <option value="low">Bajo Rendimiento (Netbooks/Ahorro Batería)</option>
            </select>
            <div style="display:flex; gap: 10px; margin-top: 20px;">
                <button type="button" class="btn" style="flex: 1;" onclick="saveSettings()">Guardar Config</button>
                <button type="button" class="btn btn-outline" style="flex: 1;" onclick="closeModal('settingsModal')">Cancelar</button>
            </div>
        </div>
    </div>
    
    <!-- Ecualizador -->
    <div class="modal-overlay" id="eqModal">
        <div class="modal-box">
            <h3>Preajustes de Ecualizador</h3>
            <div style="display: flex; flex-direction: column; gap: 8px;">
                <button class="btn btn-outline" onclick="setEqPreset('flat')">⚖️ Normal / Plano</button>
                <button class="btn btn-outline" onclick="setEqPreset('rock')">🎸 Rock & Metal (Agudos/Graves)</button>
                <button class="btn btn-outline" onclick="setEqPreset('electronic')">⚡ Electrónica / Club (Sub-Bass)</button>
                <button class="btn btn-outline" onclick="setEqPreset('vocal')">🎤 Vocal / Podcast (Claridad)</button>
                <button class="btn btn-outline" onclick="closeModal('eqModal')" style="margin-top: 10px;">Cerrar</button>
            </div>
        </div>
    </div>

    <!-- Subir Música -->
    <div class="modal-overlay" id="uploadModal">
        <div class="modal-box">
            <h3>Subir Pista</h3>
            <form action="/upload" method="POST" enctype="multipart/form-data">
                <label>Archivo de Audio:</label>
                <input type="file" name="file" accept=".mp3,.wav,.flac,.ogg" required>
                <label>Artista:</label>
                <input type="text" name="artist" placeholder="Desconocido" autocomplete="off">
                <label>Portada (Opcional):</label>
                <input type="file" name="cover" accept="image/*">
                <button type="submit" class="btn" style="width: 100%; margin-top: 12px;">Subir Música</button>
                <button type="button" class="btn btn-outline" style="width: 100%; margin-top: 8px;" onclick="closeModal('uploadModal')">Cancelar</button>
            </form>
        </div>
    </div>

    <!-- Editar Metadatos -->
    <div class="modal-overlay" id="editModal">
        <div class="modal-box" style="width: 520px;">
            <h3>Editar Metadatos</h3>
            <input type="hidden" id="editOriginalName">
            <label>Título Archivo:</label>
            <input type="text" id="editSongTitle" placeholder="Nombre.mp3">
            <label>Artista:</label>
            <input type="text" id="editArtist">
            <label>Nueva Portada (Opcional):</label>
            <input type="file" id="editCoverFile" accept="image/*">
            <label>Letra Sincronizada (Formato LRC):</label>
            <textarea id="editLyrics" style="height: 100px; font-family: monospace;" placeholder="[00:15.30] Texto..."></textarea>
            <div style="display:flex; gap: 10px; margin-top: 12px;">
                <button type="button" class="btn" style="flex: 1;" onclick="saveSongEdits()">Guardar</button>
                <button type="button" class="btn btn-outline" style="flex: 1;" onclick="closeModal('editModal')">Cancelar</button>
            </div>
        </div>
    </div>
    
    <!-- Login -->
    <div class="modal-overlay" id="loginModal">
        <div class="modal-box">
            <h3>Iniciar Sesión</h3>
            <form action="/login" method="POST">
                <input type="text" name="username" placeholder="Usuario" required>
                <input type="password" name="password" placeholder="Contraseña" required>
                <button type="submit" class="btn" style="width: 100%; margin-top: 15px;">Entrar</button>
                <button type="button" class="btn btn-outline" style="width: 100%; margin-top: 10px;" onclick="closeModal('loginModal')">Cancelar</button>
            </form>
        </div>
    </div>

    <!-- Registro -->
    <div class="modal-overlay" id="registerModal">
        <div class="modal-box">
            <h3>Crear Cuenta</h3>
            <form action="/register" method="POST">
                <input type="text" name="username" placeholder="Usuario" required>
                <input type="text" name="display_name" placeholder="Nombre a mostrar" required>
                <input type="password" name="password" placeholder="Contraseña" required>
                <button type="submit" class="btn" style="width: 100%; margin-top: 15px;">Registrarse</button>
                <button type="button" class="btn btn-outline" style="width: 100%; margin-top: 10px;" onclick="closeModal('registerModal')">Cancelar</button>
            </form>
        </div>
    </div>

    <!-- Nueva Playlist -->
    <div class="modal-overlay" id="playlistModal">
        <div class="modal-box">
            <h3>Nueva Playlist</h3>
            <input type="text" id="newPlaylistName" placeholder="Nombre de la playlist">
            <button type="button" class="btn" style="width: 100%; margin-top: 15px;" onclick="createPlaylist()">Crear Playlist</button>
            <button type="button" class="btn btn-outline" style="width: 100%; margin-top: 10px;" onclick="closeModal('playlistModal')">Cancelar</button>
        </div>
    </div>

    <!-- Perfil -->
    <div class="modal-overlay" id="profileModal">
        <div class="modal-box" style="text-align: center;">
            <h3>Mi Perfil</h3>
            <form action="/update_profile" method="POST" enctype="multipart/form-data">
                <div style="margin: 15px 0;">
                    {% if current_user and current_user.get('avatar') %}
                        <img src="/profiles/{{ current_user['avatar'] }}" style="width: 100px; height: 100px; border-radius: 50%; object-fit: cover; border: 3px solid var(--primary-color);">
                    {% else %}
                        <div style="width: 100px; height: 100px; border-radius: 50%; background: var(--primary-color); color: #000; font-size: 3rem; display: flex; align-items: center; justify-content: center; margin: 0 auto; font-weight: bold;">
                            {% if current_user %}{{ current_user['display_name'][0]|upper }}{% endif %}
                        </div>
                    {% endif %}
                </div>
                <input type="file" name="avatar" accept="image/*" style="margin-bottom: 10px;">
                <input type="text" name="display_name" value="{% if current_user %}{{ current_user['display_name'] }}{% endif %}" placeholder="Nombre a mostrar">
                <button type="submit" class="btn" style="width: 100%; margin-top: 10px;">Actualizar Perfil</button>
            </form>
            <a href="/logout" style="text-decoration:none;"><button class="btn btn-danger" style="width: 100%; margin-top: 15px;">Cerrar Sesión</button></a>
            <button type="button" class="btn btn-outline" style="width: 100%; margin-top: 10px;" onclick="closeModal('profileModal')">Cerrar</button>
        </div>
    </div>
    
    <script>
        let userSettings = {{ (current_user.get('settings', {}) if current_user else {'primary_color': '#00ffa3', 'bg_color': '#050807', 'performance': 'high'}) | tojson }};
        let playlistNames = {{ playlists | tojson }};
        let likedSongs = {{ (current_user.get('liked_songs', []) if current_user else []) | tojson }};
        
        function applySettingsToUI(settings) {
            if(settings.primary_color) {
                document.documentElement.style.setProperty('--primary-color', settings.primary_color);
                document.documentElement.style.setProperty('--primary-glow', settings.primary_color + '59');
                document.getElementById('setPrimaryColor').value = settings.primary_color;
            }
            if(settings.bg_color) {
                document.documentElement.style.setProperty('--bg-color', settings.bg_color);
                document.getElementById('setBgColor').value = settings.bg_color;
            }
            if(settings.performance) {
                if(settings.performance === 'low') document.body.classList.add('low-performance');
                else document.body.classList.remove('low-performance');
                document.getElementById('setPerformance').value = settings.performance;
            }
        }
        applySettingsToUI(userSettings);

        function applyTheme(primary, bg) {
            document.getElementById('setPrimaryColor').value = primary;
            document.getElementById('setBgColor').value = bg;
            document.documentElement.style.setProperty('--primary-color', primary);
            document.documentElement.style.setProperty('--primary-glow', primary + '59');
            document.documentElement.style.setProperty('--bg-color', bg);
        }

        function saveSettings() {
            const data = {
                primary_color: document.getElementById('setPrimaryColor').value,
                bg_color: document.getElementById('setBgColor').value,
                performance: document.getElementById('setPerformance').value
            };
            fetch('/api/settings', {
                method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
            }).then(r => r.json()).then(res => {
                if(res.success) { applySettingsToUI(data); closeModal('settingsModal'); showToast('Ajustes guardados', 'success'); } 
                else { showToast('Inicia sesión para guardar', 'error'); }
            });
        }

        function toggleSidebar() {
            document.getElementById('sidebar').classList.toggle('open');
        }

        let currentPlaylist = [], originalPlaylist = [], queue = [];
        let currentIndex = -1, isShuffle = false, isLooping = false, currentSpeed = 1.0;
        let currentlyPlayingFile = '', parsedLyrics = [], currentActiveIndex = -1;
        let ctxType = '', ctxName = '';

        const audio = document.getElementById('audioPlayer');
        const playPauseBtn = document.getElementById('playPauseBtn');
        const progressBar = document.getElementById('progressBar');
        const volumeSlider = document.getElementById('volumeSlider');
        const volumeToggleBtn = document.getElementById('volumeToggleBtn');
        const volumePopup = document.getElementById('volumePopup');
        const coverBox = document.getElementById('coverBox');
        
        let audioCtx, sourceNode, bassFilter, midFilter, trebleFilter, analyser;
        let isBassBoosted = false, lastVisualizerFrame = 0;

        // Lógica de la mini ventana emergente de volumen
        volumeToggleBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            volumePopup.classList.toggle('hidden');
        });

        document.addEventListener('click', (e) => {
            if (!volumePopup.contains(e.target) && e.target !== volumeToggleBtn) {
                volumePopup.classList.add('hidden');
            }
        });

        function initAudioContext() {
            if (audioCtx) return;
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            sourceNode = audioCtx.createMediaElementSource(audio);
            
            bassFilter = audioCtx.createBiquadFilter(); bassFilter.type = 'lowshelf'; bassFilter.frequency.value = 150;
            midFilter = audioCtx.createBiquadFilter(); midFilter.type = 'peaking'; midFilter.frequency.value = 1000;
            trebleFilter = audioCtx.createBiquadFilter(); trebleFilter.type = 'highshelf'; trebleFilter.frequency.value = 4000;
            analyser = audioCtx.createAnalyser(); analyser.fftSize = 128;
            
            sourceNode.connect(bassFilter).connect(midFilter).connect(trebleFilter).connect(analyser).connect(audioCtx.destination);
            requestAnimationFrame(drawVisualizer);
        }

        function setEqPreset(preset) {
            initAudioContext();
            const btn = document.getElementById('eqBtn');
            bassFilter.gain.value = preset === 'rock' ? 6 : preset === 'electronic' ? 10 : preset === 'vocal' ? -3 : 0;
            midFilter.gain.value = preset === 'rock' ? -2 : preset === 'electronic' ? 2 : preset === 'vocal' ? 6 : 0;
            trebleFilter.gain.value = preset === 'rock' ? 7 : preset === 'electronic' ? 5 : preset === 'vocal' ? 2 : 0;
            btn.innerText = `🎛️ EQ: ${preset.charAt(0).toUpperCase() + preset.slice(1)}`;
            showToast(`EQ: ${preset}`, 'success');
            closeModal('eqModal');
        }

        function drawVisualizer(timestamp) {
            requestAnimationFrame(drawVisualizer);
            const isLowPerf = document.body.classList.contains('low-performance');
            
            if(isLowPerf && (timestamp - lastVisualizerFrame < 65)) return;
            lastVisualizerFrame = timestamp;

            const canvas = document.getElementById('visualizerCanvas');
            if(!canvas) return;
            const ctx = canvas.getContext('2d');
            canvas.width = canvas.offsetWidth; canvas.height = canvas.offsetHeight;
            
            const bufferLength = analyser.frequencyBinCount;
            const dataArray = new Uint8Array(bufferLength);
            analyser.getByteFrequencyData(dataArray);
            
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            const barWidth = (canvas.width / bufferLength) * (isLowPerf ? 4 : 2.2);
            let x = 0;
            const step = isLowPerf ? 2 : 1; 
            
            for(let i = 0; i < bufferLength; i += step) {
                const barHeight = (dataArray[i] / 255) * canvas.height;
                ctx.fillStyle = document.documentElement.style.getPropertyValue('--primary-color') || '#00ffa3';
                ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);
                x += barWidth + (isLowPerf ? 4 : 2);
            }
        }

        function toggleBassBoost() {
            initAudioContext();
            isBassBoosted = !isBassBoosted;
            bassFilter.gain.value = isBassBoosted ? 14 : 0;
            document.getElementById('bassBtn').classList.toggle('active', isBassBoosted);
            document.getElementById('bassBtn').innerText = isBassBoosted ? '🔊 Bass Boost ON' : '🔊 Bass Boost OFF';
        }

        document.addEventListener('keydown', (e) => {
            if (['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName)) return;
            switch(e.code) {
                case 'Space': e.preventDefault(); togglePlayPause(); break;
                case 'ArrowRight': e.preventDefault(); nextSong(); break;
                case 'ArrowLeft': e.preventDefault(); prevSong(); break;
                case 'ArrowUp': e.preventDefault(); audio.volume = Math.min(1, audio.volume + 0.1); volumeSlider.value = audio.volume; break;
                case 'ArrowDown': e.preventDefault(); audio.volume = Math.max(0, audio.volume - 0.1); volumeSlider.value = audio.volume; break;
                case 'KeyM': e.preventDefault(); toggleMute(); break;
                case 'KeyL': e.preventDefault(); toggleLoop(); break;
                case 'KeyS': e.preventDefault(); toggleShuffle(); break;
                case 'KeyF': e.preventDefault(); toggleLike(); break;
            }
        });

        volumeSlider.addEventListener('input', (e) => { audio.volume = e.target.value; });
        let isMuted = false, lastVolume = 1;
        function toggleMute() {
            if(isMuted) { audio.volume = lastVolume; volumeSlider.value = lastVolume; isMuted = false; }
            else { lastVolume = audio.volume; audio.volume = 0; volumeSlider.value = 0; isMuted = true; }
        }

        function formatTime(sec) {
            if (isNaN(sec)) return '0:00';
            return Math.floor(sec / 60) + ':' + Math.floor(sec % 60).toString().padStart(2, '0');
        }

        function openModal(id) { 
            const el = document.getElementById(id);
            if(el) el.style.display = 'flex'; 
        }
        function closeModal(id) { 
            const el = document.getElementById(id);
            if(el) el.style.display = 'none'; 
        }

        document.addEventListener('click', (e) => {
            if (!e.target.closest('#contextMenu')) document.getElementById('contextMenu').style.display = 'none';
        });

        function switchTab(tab) {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.section-view').forEach(v => v.classList.remove('active'));
            const map = { 'songs': 0, 'playlists': 1, 'queue': 2, 'favorites': 3 };
            document.querySelectorAll('.tab-btn')[map[tab] || 0].classList.add('active');
            document.getElementById(tab + 'View').classList.add('active');
        }

        function filterItems() {
            const q = document.getElementById('searchBox').value.toLowerCase();
            document.querySelectorAll('#songList .item-row').forEach(el => {
                el.style.display = el.dataset.name.includes(q) ? 'flex' : 'none';
            });
        }

        function openContextMenu(e, type, name) {
            e.preventDefault();
            ctxType = type; ctxName = name;
            const menu = document.getElementById('contextMenu');
            menu.style.top = Math.min(e.clientY, window.innerHeight - 240) + 'px';
            menu.style.left = Math.min(e.clientX, window.innerWidth - 220) + 'px';
            document.getElementById('ctxAddPl').style.display = type === 'song' ? 'flex' : 'none';
            document.getElementById('ctxEditBtn').style.display = type === 'song' ? 'flex' : 'none';
            document.getElementById('ctxDownload').style.display = type === 'song' ? 'flex' : 'none';
            menu.style.display = 'block';
        }

        function playSong(filename, element) {
            initAudioContext();
            if(audioCtx.state === 'suspended') audioCtx.resume();
            currentlyPlayingFile = filename;
            
            document.querySelectorAll('.item-row').forEach(el => el.classList.remove('active'));
            if(element) element.classList.add('active');

            if (currentPlaylist.length === 0) {
                currentPlaylist = Array.from(document.querySelectorAll('#songList .song-row')).map(el => el.dataset.raw);
                originalPlaylist = [...currentPlaylist];
            }
            currentIndex = currentPlaylist.indexOf(filename);

            document.getElementById('nowPlaying').innerText = filename.replace(/\.[^/.]+$/, '');
            updateLikeButton(filename);

            fetch('/api/metadata/' + encodeURIComponent(filename))
                .then(r => r.json())
                .then(data => {
                    document.getElementById('artistPlaying').innerText = data.artist || 'Desconocido';
                    renderLyrics(data.lyrics);
                    coverBox.innerHTML = data.cover ? `<img src="/covers/${data.cover}" style="width:100%;height:100%;border-radius:16px;object-fit:cover;">` : '💿';
                });

            audio.src = '/stream/' + encodeURIComponent(filename);
            audio.playbackRate = currentSpeed;
            audio.play();
            playPauseBtn.innerText = '⏸';
            coverBox.classList.add('playing');
        }

        function togglePlayPause() {
            if (!audio.src) return;
            initAudioContext();
            if(audioCtx.state === 'suspended') audioCtx.resume();
            if (audio.paused) { audio.play(); playPauseBtn.innerText = '⏸'; coverBox.classList.add('playing'); } 
            else { audio.pause(); playPauseBtn.innerText = '▶'; coverBox.classList.remove('playing'); }
        }

        function handleEnded() {
            if (queue.length > 0) { playSong(queue.shift(), null); renderQueue(); } 
            else if (isLooping) { audio.currentTime = 0; audio.play(); } 
            else { nextSong(); }
        }

        function nextSong() {
            if (queue.length > 0) { playSong(queue.shift(), null); renderQueue(); return; }
            if (currentPlaylist.length === 0) return;
            currentIndex = (currentIndex + 1) % currentPlaylist.length;
            playSong(currentPlaylist[currentIndex], null);
        }

        function prevSong() {
            if (currentPlaylist.length === 0) return;
            if (audio.currentTime > 3) { audio.currentTime = 0; return; }
            currentIndex = (currentIndex - 1 + currentPlaylist.length) % currentPlaylist.length;
            playSong(currentPlaylist[currentIndex], null);
        }

        function toggleLoop() {
            isLooping = !isLooping;
            document.getElementById('loopBtn').classList.toggle('active-state', isLooping);
            showToast(isLooping ? 'Bucle activado' : 'Bucle desactivado');
        }

        function toggleShuffle() {
            isShuffle = !isShuffle;
            document.getElementById('shuffleBtn').classList.toggle('active-state', isShuffle);
            if (isShuffle) { currentPlaylist.sort(() => Math.random() - 0.5); showToast('Shuffle activado'); } 
            else { currentPlaylist = [...originalPlaylist]; showToast('Shuffle desactivado'); }
        }

        function cycleSpeed() {
            const speeds = [1.0, 1.25, 1.5, 0.75];
            currentSpeed = speeds[(speeds.indexOf(currentSpeed) + 1) % speeds.length];
            audio.playbackRate = currentSpeed;
            document.getElementById('speedBtn').innerText = currentSpeed + 'x';
        }

        function toggleLike() {
            if (!currentlyPlayingFile) return;
            fetch('/api/like', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({song: currentlyPlayingFile}) })
                .then(r => r.json()).then(data => {
                    const btn = document.getElementById('likeBtn');
                    if(data.liked) { btn.classList.add('liked'); btn.innerText = '❤️'; showToast('Añadido a favoritos'); } 
                    else { btn.classList.remove('liked'); btn.innerText = '🤍'; showToast('Eliminado'); }
                });
        }
        function updateLikeButton(f) {
            const btn = document.getElementById('likeBtn'); if(!btn) return;
            if(likedSongs.includes(f)) { btn.classList.add('liked'); btn.innerText = '❤️'; }
            else { btn.classList.remove('liked'); btn.innerText = '🤍'; }
        }

        function loadPlaylist(plName) {
            fetch('/api/playlist/' + encodeURIComponent(plName)).then(r => r.json()).then(songs => {
                if(songs.length > 0) { currentPlaylist = songs; originalPlaylist = [...songs]; playSong(songs[0], null); switchTab('songs'); } 
                else { showToast('Lista vacía', 'error'); }
            });
        }

        function ctxAddToQueue() { queue.push(ctxName); renderQueue(); showToast('Añadido a la cola'); }
        function renderQueue() {
            document.getElementById('queueList').innerHTML = queue.length === 0 ? '<div style="text-align: center; color: #888;">Cola vacía.</div>' :
                queue.map((s, i) => `<li class="item-row"><div class="item-title">${i+1}. ${s}</div></li>`).join('');
        }

        function renderLyrics(text) {
            const container = document.getElementById('lyricsContent');
            parsedLyrics = [];
            if (!text) { container.innerHTML = '<div style="opacity: 0.5; margin-top: 40px;">Sin letra sincronizada.</div>'; return; }
            let lines = text.split('\\n');
            container.innerHTML = lines.map((line, idx) => {
                let match = /^\{(\d{2}):(\d{2}(?:\.\d{2})?)\}(.*)$/.exec(line.trim()) || /^\[(\d{2}):(\d{2}(?:\.\d{2})?)\](.*)$/.exec(line.trim());
                if (match) {
                    parsedLyrics.push({time: parseInt(match[1])*60 + parseFloat(match[2]), id: 'lyric-'+idx});
                    return `<div class="lyric-line" id="lyric-${idx}" onclick="audio.currentTime=${parsedLyrics[parsedLyrics.length-1].time}">${match[3] || '...'}</div>`;
                }
                return `<div>${line}</div>`;
            }).join('');
        }

        audio.addEventListener('timeupdate', () => {
            if (!isNaN(audio.duration)) {
                progressBar.value = audio.currentTime;
                progressBar.max = audio.duration;
                document.getElementById('currentTime').innerText = formatTime(audio.currentTime);
                document.getElementById('durationTime').innerText = '-' + formatTime(audio.duration - audio.currentTime);
                
                let activeIdx = -1;
                parsedLyrics.forEach((l, idx) => { if (audio.currentTime >= l.time - 0.2) activeIdx = idx; });
                if (activeIdx !== currentActiveIndex) {
                    currentActiveIndex = activeIdx;
                    document.querySelectorAll('.lyric-line').forEach(el => el.classList.remove('active'));
                    if (activeIdx > -1) {
                        const el = document.getElementById(parsedLyrics[activeIdx].id);
                        if(el) {
                            el.classList.add('active');
                            if(!document.body.classList.contains('low-performance')){
                                el.scrollIntoView({behavior: 'smooth', block: 'center'});
                            }
                        }
                    }
                }
            }
        });
        progressBar.addEventListener('input', () => { audio.currentTime = progressBar.value; });

        function showToast(msg, type='info') {
            const c = document.getElementById('toastContainer');
            const t = document.createElement('div'); t.className = 'toast';
            t.innerHTML = `<span>${type==='success'?'✅':type==='error'?'❌':'ℹ️'}</span> <span>${msg}</span>`;
            c.appendChild(t);
            setTimeout(() => { t.style.opacity = '0'; setTimeout(() => t.remove(), 300); }, 3000);
        }

        function createPlaylist() {
            const name = document.getElementById('newPlaylistName').value;
            if (!name) return;
            fetch('/create_playlist', {
                method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({name: name})
            }).then(r => r.json()).then(res => {
                if(res.success) location.reload(); else showToast(res.error, 'error');
            });
        }

        function ctxPlay() { playSong(ctxName, null); }
        function ctxDownloadFile() { window.location.href = '/download/' + encodeURIComponent(ctxName); }
        function ctxDelete() {
            if (!confirm(`¿Eliminar "${ctxName}"?`)) return;
            fetch('/delete_song', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({name: ctxName})})
                .then(r=>r.json()).then(res => { if(res.success) location.reload(); });
        }
        function ctxAddToPl() {
            const pl = prompt('Ingresa el nombre de la playlist:\\n' + playlistNames.join('\\n'));
            if (!pl) return;
            fetch('/add_to_playlist', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({playlist: pl, song: ctxName})})
                .then(r => r.json()).then(d => showToast(d.message, 'success'));
        }
        function ctxEdit() {
            document.getElementById('editOriginalName').value = ctxName;
            document.getElementById('editSongTitle').value = ctxName;
            fetch('/api/metadata/' + encodeURIComponent(ctxName)).then(r => r.json()).then(d => {
                document.getElementById('editArtist').value = d.artist || '';
                document.getElementById('editLyrics').value = d.lyrics || '';
                openModal('editModal');
            });
        }
        function saveSongEdits() {
            const fd = new FormData();
            fd.append('song', document.getElementById('editOriginalName').value);
            fd.append('new_title', document.getElementById('editSongTitle').value);
            fd.append('artist', document.getElementById('editArtist').value);
            fd.append('lyrics', document.getElementById('editLyrics').value);
            const cover = document.getElementById('editCoverFile').files[0];
            if(cover) fd.append('cover', cover);
            fetch('/update_metadata', {method: 'POST', body: fd}).then(() => location.reload());
        }
    </script>
</body>
</html>
"""

# --- RUTAS FLASK COMPLETAS ---
@app.route('/')
def index():
    songs = [f for f in os.listdir(MUSIC_FOLDER) if f.lower().endswith(('.mp3', '.wav', '.flac', '.ogg'))] if os.path.exists(MUSIC_FOLDER) else []
    playlists = load_json(PLAYLISTS_FILE, {})
    current_user = load_json(USERS_FILE, {}).get(session.get('username')) if 'username' in session else None
    return render_template_string(HTML_TEMPLATE, songs=sorted(songs), playlists=list(playlists.keys()), current_user=current_user)

@app.route('/api/settings', methods=['POST'])
def update_settings():
    if 'username' not in session: return jsonify({'error': 'No auth'}), 401
    users = load_json(USERS_FILE, {})
    users[session['username']].setdefault('settings', {}).update(request.json)
    save_json(USERS_FILE, users)
    return jsonify({'success': True})

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'username' not in session: return redirect(url_for('index'))
    file = request.files.get('file')
    if file and file.filename:
        filename = secure_filename(file.filename)
        file.save(os.path.join(MUSIC_FOLDER, filename))
        artist = request.form.get('artist', 'Desconocido')
        cover_file = request.files.get('cover')
        c_name = None
        if cover_file and cover_file.filename:
            c_name = f"{os.path.splitext(filename)[0]}_{secure_filename(cover_file.filename)}"
            cover_file.save(os.path.join(COVERS_FOLDER, c_name))
        meta = load_json(METADATA_FILE, {})
        meta[filename] = {'artist': artist, 'cover': c_name, 'lyrics': ''}
        save_json(METADATA_FILE, meta)
    return redirect(url_for('index'))

@app.route('/update_metadata', methods=['POST'])
def update_song_metadata():
    if 'username' not in session: return jsonify({'error': 'No auth'}), 401
    song = request.form.get('song')
    new_title = secure_filename(request.form.get('new_title', song))
    meta = load_json(METADATA_FILE, {})
    if song not in meta: meta[song] = {'artist': 'Desconocido', 'cover': None, 'lyrics': ''}
    
    meta[song]['artist'] = request.form.get('artist', 'Desconocido')
    meta[song]['lyrics'] = request.form.get('lyrics', '')
    
    cover_file = request.files.get('cover')
    if cover_file and cover_file.filename:
        c_name = f"{os.path.splitext(song)[0]}_{secure_filename(cover_file.filename)}"
        cover_file.save(os.path.join(COVERS_FOLDER, c_name))
        meta[song]['cover'] = c_name

    if new_title != song:
        ext = os.path.splitext(song)[1]
        if not new_title.endswith(ext): new_title += ext
        old_path = os.path.join(MUSIC_FOLDER, song)
        new_path = os.path.join(MUSIC_FOLDER, new_title)
        if os.path.exists(old_path):
            os.rename(old_path, new_path)
            meta[new_title] = meta.pop(song)
    save_json(METADATA_FILE, meta)
    return jsonify({'success': True})

@app.route('/api/like', methods=['POST'])
def toggle_like():
    if 'username' not in session: return jsonify({'error': 'No auth'}), 401
    song, u = request.json.get('song'), session['username']
    users = load_json(USERS_FILE, {})
    liked = song not in users[u]['liked_songs']
    if liked: users[u]['liked_songs'].append(song)
    else: users[u]['liked_songs'].remove(song)
    save_json(USERS_FILE, users)
    return jsonify({'success': True, 'liked': liked})

@app.route('/register', methods=['POST'])
def register():
    u, p, d = request.form.get('username').strip(), request.form.get('password').strip(), request.form.get('display_name').strip()
    users = load_json(USERS_FILE, {})
    if u not in users:
        users[u] = {'password': p, 'display_name': d, 'avatar': None, 'liked_songs': [], 'settings': {'primary_color': '#00ffa3', 'bg_color': '#050807', 'performance': 'high'}}
        save_json(USERS_FILE, users)
        session['username'] = u
    return redirect(url_for('index'))

@app.route('/login', methods=['POST'])
def login():
    u, p = request.form.get('username').strip(), request.form.get('password').strip()
    users = load_json(USERS_FILE, {})
    if u in users and users[u]['password'] == p: session['username'] = u
    return redirect(url_for('index'))

@app.route('/logout')
def logout(): 
    session.pop('username', None) 
    return redirect(url_for('index'))

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'username' not in session: return redirect(url_for('index'))
    u = session['username']
    users = load_json(USERS_FILE, {})
    users[u]['display_name'] = request.form.get('display_name', users[u]['display_name'])
    
    avatar_file = request.files.get('avatar')
    if avatar_file and avatar_file.filename:
        a_name = f"avatar_{u}_{secure_filename(avatar_file.filename)}"
        avatar_file.save(os.path.join(PROFILES_FOLDER, a_name))
        users[u]['avatar'] = a_name
        
    save_json(USERS_FILE, users)
    return redirect(url_for('index'))

@app.route('/create_playlist', methods=['POST'])
def create_playlist():
    if 'username' not in session: return jsonify({'error': 'No auth'}), 401
    name = request.json.get('name')
    playlists = load_json(PLAYLISTS_FILE, {})
    if name and name not in playlists:
        playlists[name] = []
        save_json(PLAYLISTS_FILE, playlists)
        return jsonify({'success': True})
    return jsonify({'error': 'Playlist ya existe o inválida'}), 400

@app.route('/add_to_playlist', methods=['POST'])
def add_to_playlist():
    if 'username' not in session: return jsonify({'error': 'No auth'}), 401
    data = request.json
    pl_name, song = data.get('playlist'), data.get('song')
    playlists = load_json(PLAYLISTS_FILE, {})
    if pl_name in playlists:
        if song not in playlists[pl_name]:
            playlists[pl_name].append(song)
            save_json(PLAYLISTS_FILE, playlists)
            return jsonify({'success': True, 'message': 'Añadida'})
        return jsonify({'success': False, 'message': 'Ya estaba en la lista'})
    return jsonify({'error': 'No encontrada'}), 404

@app.route('/api/playlist/<name>')
def get_playlist_songs(name):
    return jsonify(load_json(PLAYLISTS_FILE, {}).get(name, []))

@app.route('/stream/<filename>')
def stream_music(filename): 
    return send_file(os.path.join(MUSIC_FOLDER, filename), conditional=True)

@app.route('/covers/<filename>')
def get_cover(filename): 
    return send_file(os.path.join(COVERS_FOLDER, filename)) if os.path.exists(os.path.join(COVERS_FOLDER, filename)) else ('', 404)

@app.route('/profiles/<filename>')
def get_profile_pic(filename):
    return send_file(os.path.join(PROFILES_FOLDER, filename)) if os.path.exists(os.path.join(PROFILES_FOLDER, filename)) else ('', 404)

@app.route('/api/metadata/<filename>')
def get_metadata(filename): 
    return jsonify(load_json(METADATA_FILE, {}).get(filename, {'artist': 'Desconocido', 'cover': None, 'lyrics': ''}))

@app.route('/download/<filename>')
def download_file(filename):
    path = os.path.join(MUSIC_FOLDER, filename)
    return send_file(path, as_attachment=True) if os.path.exists(path) else ('', 404)

@app.route('/delete_song', methods=['POST'])
def delete_song():
    if 'username' not in session: return jsonify({'error': 'No auth'}), 401
    name = request.json.get('name')
    if os.path.exists(os.path.join(MUSIC_FOLDER, name)): os.remove(os.path.join(MUSIC_FOLDER, name))
    meta = load_json(METADATA_FILE, {})
    if name in meta: 
        del meta[name]
        save_json(METADATA_FILE, meta)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
