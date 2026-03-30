from flask import Flask, render_template_string, request, redirect, url_for, session
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "saber_group_ultimate_master_2026"

# ================= DB SETUP =================
def get_db():
    conn = sqlite3.connect("system.db")
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            username TEXT UNIQUE, 
            password TEXT, 
            role TEXT DEFAULT 'User', 
            p_dashboard INTEGER DEFAULT 1, 
            p_archive INTEGER DEFAULT 1, 
            p_control INTEGER DEFAULT 0
        )""")
        conn.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT, status TEXT DEFAULT 'Pending', user_id INTEGER, deadline TEXT, priority TEXT DEFAULT 'Medium')")
        
        cursor = conn.execute("SELECT * FROM users WHERE username = 'Admin'")
        if not cursor.fetchone():
            conn.execute("""INSERT INTO users (username, password, role, p_dashboard, p_archive, p_control) 
                         VALUES ('Admin', 'admin123', 'Admin', 1, 1, 1)""")
        conn.commit()

# ================= UI TEMPLATE (THE MASTER VERSION) =================

master_html = """
<!DOCTYPE html>
<html lang="ar" data-theme="dark" data-lang="en">
<head>
    <meta charset="UTF-8">
    <title>Saber Group | Ultimate System</title>
    <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700;900&display=swap" rel="stylesheet">
    <style>
        :root { 
            --bg: #050505; --card: #111; --text: #ffffff; --accent: #00d2ff; 
            --danger: #ff4b2b; --success: #00f260; --border: #1a1a1a;
            --trans: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        [data-theme="light"] { --bg: #f5f5f7; --card: #fff; --text: #1d1d1f; --border: #d2d2d7; }
        [data-lang="ar"] { direction: rtl; }
        
        * { font-family: 'Tajawal', sans-serif; box-sizing: border-box; outline: none; }
        body { margin: 0; background: var(--bg); color: var(--text); min-height: 100vh; transition: background 0.5s; overflow-x: hidden; }
        
        header { padding: 15px 40px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); background: var(--bg); position: sticky; top:0; z-index: 100; }
        .logo-frame { width: 44px; height: 44px; border-radius: 50%; border: 2.5px solid var(--text); display: flex; justify-content: center; align-items: center; font-weight: 900; font-size: 22px; transition: var(--trans); cursor:pointer; color: #ffffff !important; }
        .logo-frame:hover { transform: rotate(360deg) scale(1.1); border-color: var(--accent); box-shadow: 0 0 20px var(--accent); }
        a:hover span { color: var(--accent) !important; text-shadow: 0 0 10px var(--accent); }

        .nav-group { display: flex; gap: 6px; background: rgba(255,255,255,0.02); padding: 5px; border-radius: 50px; border: 1px solid var(--border); }
        .nav-link { 
            padding: 10px 22px; border-radius: 50px; text-decoration: none; color: #888; font-size: 11px; font-weight: 800; transition: var(--trans); 
            border: 1px solid rgba(128, 128, 128, 0.1); background: rgba(255, 255, 255, 0.02); 
        }
        .nav-link:hover { color: var(--accent); border-color: var(--accent); transform: translateY(-3px); background: rgba(0,210,255,0.05); }
        .nav-link.active { color: var(--accent); border: 1px solid var(--accent); background: rgba(0,210,255,0.1); }

        .action-toggle { background: var(--card); border: 1px solid var(--border); color: var(--text); padding: 10px 22px; border-radius: 50px; cursor: pointer; font-size: 12px; font-weight: 800; transition: var(--trans); text-decoration:none; display:inline-flex; align-items:center; justify-content:center; gap: 8px; min-width: 100px; }
        .action-toggle:hover { 
            border-color: var(--accent); color: var(--accent); 
            transform: translateY(-3px); box-shadow: 0 5px 15px rgba(0, 210, 255, 0.15); background: rgba(0, 210, 255, 0.05);
        }
        .btn-logout:hover { border-color: var(--danger) !important; color: var(--danger) !important; background: rgba(255, 75, 43, 0.05) !important; box-shadow: 0 0 15px rgba(255, 75, 43, 0.2) !important; }

        .container { padding: 30px 40px; }
        .area-card { background: var(--card); padding: 40px; border-radius: 30px; border: 1px solid var(--border); }
        input, select { background: var(--bg); border: 1px solid var(--border); padding: 14px 25px; border-radius: 50px; color: var(--text); transition: var(--trans); }
        input:focus { border-color: var(--accent); }
        [data-theme="dark"] input[type="time"]::-webkit-calendar-picker-indicator { filter: invert(1); cursor: pointer; }

        .btn-master { background: var(--accent); border: none; color: black; padding: 12px 45px; border-radius: 50px; cursor: pointer; font-size: 16px; font-weight: 900; transition: var(--trans); }
        .btn-master:hover { transform: scale(1.05); box-shadow: 0 8px 25px var(--accent); }
        
        .task-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; margin-top: 20px; }
        .task-card { background: var(--card); border-radius: 25px; border-inline-start: 6px solid var(--accent); border-top: 1px solid var(--border); border-right: 1px solid var(--border); border-bottom: 1px solid var(--border); transition: var(--trans); padding: 25px; min-height: 180px; display: flex; flex-direction: column; justify-content: space-between; }
        .task-card:hover { transform: translateY(-8px); border-color: var(--accent); box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
        .timer-badge { font-weight: 800; font-size: 12px; color: var(--accent); background: rgba(0,210,255,0.1); padding: 6px 15px; border-radius: 12px; margin-top: 15px; display: inline-block; }
        
        .modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.85); backdrop-filter: blur(10px); }
        .modal-content { background: var(--card); margin: 10% auto; padding: 40px; border-radius: 40px; border: 1px solid var(--border); }
    
        .task-actions-area { display: flex; gap: 8px; margin-top: 20px; }
        .task-actions-area .action-toggle { flex: 1; min-width: 0; padding: 10px 5px; font-size: 11px; color: #fff !important; border: 1px solid rgba(255,255,255,0.1) !important; background: rgba(255,255,255,0.02) !important; justify-content: center; }
        .btn-task-edit:hover { border-color: #ffb400 !important; color: #ffb400 !important; box-shadow: 0 0 10px rgba(255, 180, 0, 0.2); background: rgba(255, 180, 0, 0.05) !important;}
        .btn-task-done:hover { border-color: #00f260 !important; color: #00f260 !important; box-shadow: 0 0 10px rgba(0, 242, 96, 0.2); background: rgba(0, 242, 96, 0.05) !important;}
        .btn-task-delete:hover { border-color: #ff4b2b !important; color: #ff4b2b !important; box-shadow: 0 0 10px rgba(255, 75, 43, 0.2); background: rgba(255, 75, 43, 0.05) !important;}
        
        .desc-icon { position: absolute; top: 15px; right: 15px; cursor: pointer; width: 22px; height: 22px; border-radius: 50%; border: 1.5px solid var(--accent); color: var(--accent); display: flex; justify-content: center; align-items: center; font-size: 12px; font-weight: 900; transition: var(--trans); z-index: 10; background: var(--bg); } 
        .desc-icon:hover { background: var(--accent); color: #000; transform: scale(1.2) rotate(15deg); box-shadow: 0 0 15px var(--accent); }

        .color-dot { width: 30px; height: 30px; border-radius: 50%; cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; border: 2px solid transparent; }
        .color-dot:hover { transform: scale(1.2); }
        .color-dot.active-color { border-color: #fff; box-shadow: 0 0 12px rgba(255,255,255,0.4); transform: scale(1.15); }
    </style>
</head>
<body>

<header>
    <div style="display:flex; align-items:center; gap:20px;">
        <a href="/" style="display:flex; align-items:center; gap:15px; text-decoration:none;">
            <div class="logo-frame">S</div>
            <span style="font-weight:900; font-size:22px; color:#ffffff; letter-spacing:0.5px; transition:var(--trans);">Saber Group</span>
        </a>
        <div class="nav-group">
            {% if session.get('p_control') == 1 %}
            <a href="/?mode=control" class="nav-link {{'active' if mode == 'control' else ''}}" data-t="control">Control Center</a>
            {% endif %}
            {% if session.get('p_dashboard') == 1 %}
            <a href="/?mode=tasks&view=missions" class="nav-link {{'active' if (view == 'missions' and mode != 'control') else ''}}" data-t="dashboard">Dashboard</a>
            {% endif %}
            {% if session.get('p_archive') == 1 %}
            <a href="/?mode=tasks&view=archive" class="nav-link {{'active' if view == 'archive' else ''}}" data-t="archive">Archive</a>
            {% endif %}
        </div>
    </div>
    <div style="display:flex; gap:10px;">
        <button class="action-toggle" onclick="document.getElementById('settingsModal').style.display='block'" style="width: 44px; height: 44px; padding: 0; display: flex; justify-content: center; align-items: center; border-radius: 50%; font-size: 18px; min-width: unset; flex-shrink: 0; background: var(--bg); border: 1px solid var(--border);">⚙️</button>
        <div class="action-toggle btn-logout" onclick="document.getElementById('logoutModal').style.display='block'" data-t="logout">Logout</div>
    </div>
</header>

<div id="logoutModal" class="modal">
    <div class="modal-content" style="width: 400px; text-align: center;">
        <h3 data-t="logout_msg">Are you sure?</h3>
        <div style="display:flex; gap:15px; margin-top:30px;">
            <button class="action-toggle" style="flex:1; justify-content:center;" onclick="document.getElementById('logoutModal').style.display='none'" data-t="cancel">Cancel</button>
            <a href="/logout" class="action-toggle" style="flex:1; background:var(--danger); color:white; border:none; justify-content:center;" data-t="logout">Logout</a>
        </div>
    </div>
</div>

<div id="settingsModal" class="modal">
    <div class="modal-content" style="width: 380px; text-align: center;">
        <h3 style="color: var(--accent); margin-top: 0; font-size: 22px; font-weight: 900;" data-t="settings">Settings</h3>
        <div style="display:flex; flex-direction:column; gap:15px; margin: 25px 0;">
            <div style="display:flex; gap:10px;">
                <button class="action-toggle" id="lang-toggle" style="flex:1; justify-content:center; font-size:14px;">العربية</button>
                <button class="action-toggle" id="theme-toggle" style="flex:1; justify-content:center; font-size:14px;">🌙 Theme</button>
            </div>
            <div style="text-align:center; margin-top:15px; background: rgba(0,0,0,0.2); padding: 20px; border-radius: 15px; border: 1px solid var(--border);">
                <div style="font-size:13px; color:#aaa; margin-bottom:15px; font-weight:bold;" data-t="accent_color">Accent Color</div>
                <div style="display:flex; gap:15px; justify-content:center;">
                    <div class="color-dot" data-c="#00d2ff" style="background:#00d2ff;"></div>
                    <div class="color-dot" data-c="#00f260" style="background:#00f260;"></div>
                    <div class="color-dot" data-c="#ffb400" style="background:#ffb400;"></div>
                    <div class="color-dot" data-c="#ff4b2b" style="background:#ff4b2b;"></div>
                    <div class="color-dot" data-c="#b100ff" style="background:#b100ff;"></div>
                </div>
            </div>
        </div>
        <button class="action-toggle" style="width: 100%; justify-content: center; padding: 12px; font-size:14px;" onclick="document.getElementById('settingsModal').style.display='none'" data-t="close">Close</button>
    </div>
</div>

<div id="editUserModal" class="modal"><div class="modal-content" style="width: 400px; text-align: center;"><h3 style="color: var(--accent); margin-top: 0;">Edit User</h3><form id="editUserForm" method="POST"><input name="edit_password" placeholder="New Password (leave blank to keep)" style="width: 100%; margin-bottom: 15px; padding: 12px; border-radius: 15px; border: 1px solid var(--border); background: var(--bg); color: var(--text); text-align: center;"><div style="display:flex; justify-content:center; gap:15px; margin-bottom:20px;"><label style="font-size:11px; cursor:pointer;"><input type="checkbox" name="p_dash" id="eu_dash"> Dashboard</label><label style="font-size:11px; cursor:pointer;"><input type="checkbox" name="p_arch" id="eu_arch"> Archive</label><label style="font-size:11px; cursor:pointer;"><input type="checkbox" name="p_ctrl" id="eu_ctrl"> Control Center</label></div><div style="display: flex; gap: 10px;"><button type="button" class="action-toggle" style="flex: 1; justify-content: center;" onclick="document.getElementById('editUserModal').style.display='none'" data-t="cancel">Cancel</button><button type="submit" class="btn-master" style="flex: 1; padding: 12px;">Save</button></div></form></div></div>

<div id="infoModal" class="modal">
    <div class="modal-content" style="width: 450px;">
        <h3 style="color: var(--accent); margin-top: 0; font-size: 22px; font-weight: 900; text-align: center;">Task Details</h3>
        <form id="infoForm" method="POST">
            <input name="title" id="infoTitle" required style="width: 100%; margin-bottom: 15px; padding: 12px; border-radius: 15px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font-weight: bold; text-align: center;">
            <textarea name="description" id="infoDesc" placeholder="Task Description..." style="width: 100%; height: 130px; margin-bottom: 15px; padding: 15px; border-radius: 15px; background: rgba(0,0,0,0.3); border: 1px solid var(--border); color: #ddd; font-family: 'Tajawal', sans-serif; resize: none; line-height: 1.6;"></textarea>
            <select name="priority" id="infoPriority" style="width: 100%; margin-bottom: 25px; padding: 12px; border-radius: 15px; background: var(--bg); border: 1px solid var(--border); color: var(--text); text-align: center;">
                <option value="Low">🟢 Low</option>
                <option value="Medium">🟡 Medium</option>
                <option value="High">🔴 High</option>
            </select>
            <div style="display: flex; gap: 10px;">
                <button type="button" class="action-toggle" style="flex: 1; justify-content: center;" onclick="document.getElementById('infoModal').style.display='none'" data-t="cancel">Cancel</button>
                <button type="submit" class="btn-master" style="flex: 1; padding: 12px;">Save Changes</button>
            </div>
        </form>
    </div>
</div>

<div class="container">
    {% if mode == 'control' %}
    <div class="area-card">
        <h3 data-t="manage_users">User Management</h3>
        <form method="POST" action="/admin/add_user" style="display:flex; flex-direction:column; gap:15px; margin-bottom:40px">
            <div style="display:flex; gap:12px;">
                <input name="new_username" placeholder="Username" required style="flex:1">
                <input name="new_password" type="password" placeholder="Password" required style="flex:1">
            </div>
            <div style="display:flex; gap:15px; align-items:center; background:rgba(255,255,255,0.03); padding:15px 30px; border-radius:50px; border:1px solid var(--border);">
                <span style="font-size:12px; color:var(--accent); font-weight:bold;" data-t="perms">Permissions:</span>
                <label style="font-size:11px; cursor:pointer;"><input type="checkbox" name="p_dash" checked> Dashboard</label>
                <label style="font-size:11px; cursor:pointer;"><input type="checkbox" name="p_arch" checked> Archive</label>
                <label style="font-size:11px; cursor:pointer;"><input type="checkbox" name="p_ctrl"> Control Center</label>
            </div>
            <button class="btn-master" data-t="add">Add User</button>
        </form>
        {% for user in all_users %}
        <div style="display:flex; justify-content:space-between; padding:15px 25px; border-bottom:1px solid var(--border); align-items:center;">
            <span style="font-weight:700;">👤 {{ user.username }}</span>
            {% if user.username != 'Admin' %}
            <div style="display:flex; gap:8px;">
                <a href="javascript:void(0)" class="action-toggle" style="color:#ffb400; border-color:rgba(255,180,0,0.3);" onclick="openEditUser('{{user.id}}', {{user.p_dashboard}}, {{user.p_archive}}, {{user.p_control}})">EDIT</a>
                <a href="/admin/delete_user/{{user.id}}" class="action-toggle" style="color:var(--danger); border-color:var(--danger)" data-t="remove">REMOVE</a>
            </div>
            {% endif %}
        </div>
        {% endfor %}
    </div>
    {% else %}
    <div style="background: var(--card); padding: 25px 35px; border-radius: 25px; border: 1px solid var(--border); margin-bottom: 25px; display: flex; flex-direction: column; gap: 15px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div><h3 style="margin: 0; font-size: 20px; font-weight: 900;" data-t="progress_title">Missions Progress</h3><span style="color: #888; font-size: 13px; font-weight: bold;">{{t_done}} / {{t_total}} <span data-t="completed_text">Completed</span></span></div>
            <div style="font-size: 28px; font-weight: 900; color: var(--accent);">{{t_prog}}%</div>
        </div>
        <div style="width: 100%; background: rgba(255,255,255,0.05); border-radius: 50px; height: 12px; overflow: hidden; border: 1px solid var(--border);">
            <div style="width: {{t_prog}}%; background: var(--accent); height: 100%; border-radius: 50px; transition: width 1.5s cubic-bezier(0.4, 0, 0.2, 1); box-shadow: 0 0 15px var(--accent);"></div>
        </div>
    </div>
    
    <form method="POST" action="/add" style="background:var(--card); padding:15px 35px; border-radius:100px; display:flex; gap:15px; border:1px solid var(--border); margin-bottom:40px; align-items:center;">
        <input name="title" data-p="title_p" placeholder="Mission title..." style="flex:1" required>
        <input name="description" placeholder="Description / Comment..." style="flex:1">
        <input type="time" name="target_time" style="width:140px;">
        <select name="priority">
            <option value="Low">🟢 Low</option>
            <option value="Medium" selected>🟡 Medium</option>
            <option value="High">🔴 High</option>
        </select>
        <button class="btn-master" data-t="launch">Launch</button>
    </form>

    <div class="task-grid">
        {% for task in tasks %}
        <div class="task-card" style="position: relative; border-inline-start-color: {{ '#ff4b2b' if task.priority == 'High' else '#ffb400' if task.priority == 'Medium' else '#00f260' }};">
            
            <div>
                <div style="font-weight:900; font-size:20px; line-height:1.4; padding-inline-end:30px; margin-bottom:6px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; {{'text-decoration:line-through; opacity:0.5;' if task.status == 'Accepted' else ''}}">{{task.title}}</div>
                <div style="font-size:13px; color:#aaa; font-weight:500; line-height:1.5; padding-inline-end:30px; margin-bottom:15px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; {{'opacity:0.5;' if task.status == 'Accepted' else ''}}">{{task.description or ''}}</div>
            </div>
            
            <div class="desc-icon" data-id="{{task.id}}" data-title="{{task.title}}" data-desc="{{task.description or ''}}" data-prio="{{task.priority}}" onclick="openInfoModal(this)">!</div>
            
            {% if task.deadline and task.status == 'Pending' %}
            <span class="timer-badge" data-deadline="{{task.deadline}}">⏳ 00:00:00</span>
            {% endif %}
            
            <div class="task-actions-area">
                <a href="javascript:void(0)" class="action-toggle btn-task-edit" data-id="{{task.id}}" data-title="{{task.title}}" data-desc="{{task.description or ''}}" data-prio="{{task.priority}}" onclick="openInfoModal(this)">EDIT</a>
                <a href="/update/{{task.id}}/{{'Pending' if task.status == 'Accepted' else 'Accepted'}}" class="action-toggle btn-task-done">{{'RESTORE' if task.status == 'Accepted' else 'DONE'}}</a>
                <a href="/delete/{{task.id}}" class="action-toggle btn-task-delete" data-t="delete">DELETE</a>
            </div>
        </div>
        {% endfor %}
    </div>
    {% endif %}
</div>

<script>
    const i18n = {
        en: { control: "Control Center", dashboard: "Dashboard", archive: "Archive", logout: "Logout", launch: "Launch", delete: "DELETE", add: "Add User", manage_users: "User Management", title_p: "Mission title...", logout_msg: "Are you sure?", cancel: "Cancel", remove: "REMOVE", perms: "Permissions:", settings: "Settings", accent_color: "Theme Color", close: "Close", progress_title: "Missions Progress", completed_text: "Completed" },
        ar: { control: "لوحة التحكم", dashboard: "المهام", archive: "الأرشيف", logout: "خروج", launch: "إطلاق", delete: "حذف", add: "إضافة مستخدم", manage_users: "إدارة المستخدمين", title_p: "عنوان المهمة...", logout_msg: "هل أنت متأكد؟", cancel: "إلغاء", remove: "حذف", perms: "الصلاحيات:", settings: "الإعدادات", accent_color: "لون النظام", close: "إغلاق", progress_title: "نسبة الإنجاز", completed_text: "مكتملة" }
    };

    function updateUI() {
        const lang = localStorage.getItem('saber_lang') || 'en';
        document.documentElement.setAttribute('data-lang', lang);
        document.getElementById('lang-toggle').innerText = lang === 'en' ? 'العربية' : 'English';
        document.querySelectorAll('[data-t]').forEach(el => { if (i18n[lang][el.dataset.t]) el.innerText = i18n[lang][el.dataset.t]; });
        document.querySelectorAll('[data-p]').forEach(el => { if (i18n[lang][el.dataset.p]) el.placeholder = i18n[lang][el.dataset.p]; });
    }
// تشغيل الثيم المحفوظ (دارك/لايت)
    const savedTheme = localStorage.getItem('saber_theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    document.getElementById('theme-toggle').innerText = savedTheme === 'dark' ? '🌙 Theme' : '☀️ Theme';
    // تشغيل الألوان
    const savedColor = localStorage.getItem('saber_color') || '#00d2ff';
    document.documentElement.style.setProperty('--accent', savedColor);
    
    document.querySelectorAll('.color-dot').forEach(dot => {
        if(dot.dataset.c === savedColor) dot.classList.add('active-color');
        dot.onclick = () => {
            document.querySelectorAll('.color-dot').forEach(d => d.classList.remove('active-color'));
            dot.classList.add('active-color');
            document.documentElement.style.setProperty('--accent', dot.dataset.c);
            localStorage.setItem('saber_color', dot.dataset.c);
        };
    });

    document.getElementById('lang-toggle').onclick = () => {
        localStorage.setItem('saber_lang', (localStorage.getItem('saber_lang') || 'en') === 'en' ? 'ar' : 'en');
        updateUI();
    };

    document.getElementById('theme-toggle').onclick = () => {
        const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', theme);
        document.getElementById('theme-toggle').innerText = theme === 'dark' ? '🌙 Theme' : '☀️ Theme';
        localStorage.setItem('saber_theme', theme); // ده سطر الحفظ السحري
    };

    function openEditUser(id, dash, arch, ctrl) {
        document.getElementById('editUserForm').action = '/admin/edit_user/' + id;
        document.getElementById('eu_dash').checked = dash === 1;
        document.getElementById('eu_arch').checked = arch === 1;
        document.getElementById('eu_ctrl').checked = ctrl === 1;
        document.getElementById('editUserModal').style.display = 'block';
    }
    
    function openInfoModal(el) {
        document.getElementById('infoForm').action = '/edit/' + el.getAttribute('data-id');
        document.getElementById('infoTitle').value = el.getAttribute('data-title');
        document.getElementById('infoDesc').value = el.getAttribute('data-desc');
        document.getElementById('infoPriority').value = el.getAttribute('data-prio');
        document.getElementById('infoModal').style.display = 'block';
    }

    setInterval(() => {
        document.querySelectorAll("[data-deadline]").forEach(el => {
            const diff = new Date(el.dataset.deadline).getTime() - new Date().getTime();
            if (diff <= 0) { el.innerHTML = "Expired ⛔"; return; }
            const h = Math.floor(diff / 3600000), m = Math.floor((diff % 3600000) / 60000), s = Math.floor((diff % 60000) / 1000);
            el.innerHTML = `⏳ ${h}h ${m}m ${s}s`;
        });
    }, 1000);

    updateUI();
</script>
</body>
</html>
"""

# ================= ROUTES =================

@app.route("/")
def index():
    if "user_id" not in session:
        return render_template_string("""
        <body style="background:#050505; color:white; font-family:'Tajawal',sans-serif; display:flex; justify-content:center; align-items:center; height:100vh; margin:0;">
            <form method="POST" action="/login_action" style="background:#111; padding:50px; border-radius:40px; border:1px solid #222; text-align:center; width:380px;">
                <div style="width:65px; height:65px; border:3px solid white; border-radius:50%; display:flex; justify-content:center; align-items:center; margin:0 auto 25px; font-size:30px; font-weight:900;">S</div>
                <h2 style="margin-bottom:20px;">Saber Group</h2>
                {% if request.args.get('error') %}
                <div style="color:#ff4b2b; font-size:13px; font-weight:bold; margin-bottom:15px; background:rgba(255,75,43,0.1); padding:10px; border-radius:10px;">Invalid Username or Password</div>
                {% endif %}
                <input name="username" placeholder="Username" required style="width:100%; padding:15px; margin:10px 0; border-radius:50px; border:1px solid #333; background:#050505; color:white; text-align:center; outline:none;">
                <input type="password" name="password" placeholder="Password" required style="width:100%; padding:15px; margin:10px 0; border-radius:50px; border:1px solid #333; background:#050505; color:white; text-align:center; outline:none;">
                <button style="width:100%; padding:15px; border-radius:50px; border:none; background:#00d2ff; color:black; font-weight:900; cursor:pointer; margin-top:20px;">LOGIN</button>
            </form>
        </body>""")
    
    view = request.args.get('view', 'missions')
    mode = request.args.get('mode', 'tasks')

    if mode == 'control' and session.get('p_control') != 1: return redirect("/")
    if view == 'missions' and session.get('p_dashboard') != 1 and mode != 'control': 
        return redirect("/?view=archive") if session.get('p_archive') == 1 else redirect("/logout")

    with get_db() as conn:
        all_users = conn.execute("SELECT * FROM users").fetchall()
        status_filter = 'Pending' if view == 'missions' else 'Accepted'
        tasks = conn.execute("SELECT * FROM tasks WHERE user_id = ? AND status = ? ORDER BY id DESC", (session["user_id"], status_filter)).fetchall()
        
        t_total = conn.execute("SELECT COUNT(id) as c FROM tasks WHERE user_id = ?", (session["user_id"],)).fetchone()['c']
        t_done = conn.execute("SELECT COUNT(id) as c FROM tasks WHERE user_id = ? AND status = 'Accepted'", (session["user_id"],)).fetchone()['c']
        t_prog = int((t_done / t_total) * 100) if t_total > 0 else 0
    
    return render_template_string(master_html, all_users=all_users, tasks=tasks, mode=mode, view=view, t_total=t_total, t_done=t_done, t_prog=t_prog)

@app.route("/login_action", methods=["POST"])
def login_action():
    un, pw = request.form.get("username"), request.form.get("password")
    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (un, pw)).fetchone()
    if user: 
        session.clear()
        session["user_id"], session["username"] = user["id"], user["username"]
        session["p_dashboard"], session["p_archive"], session["p_control"] = user["p_dashboard"], user["p_archive"], user["p_control"]
        return redirect("/")
    return redirect("/?error=1")

@app.route("/logout")
def logout():
    session.clear(); return redirect("/")

@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title")
    description = request.form.get("description")
    target_time = request.form.get("target_time")
    priority = request.form.get("priority")
    deadline = None
    if target_time:
        try:
            h, m = map(int, target_time.split(':'))
            now = datetime.now()
            target_dt = now.replace(hour=h, minute=m, second=0, microsecond=0)
            if target_dt <= now: target_dt += timedelta(days=1)
            deadline = (datetime.utcnow() + (target_dt - now)).isoformat() + "Z"
        except: pass
    with get_db() as conn:
        conn.execute("INSERT INTO tasks (title, description, status, user_id, deadline, priority) VALUES (?, ?, 'Pending', ?, ?, ?)", (title, description, session["user_id"], deadline, priority))
        conn.commit()
    return redirect("/")

@app.route("/edit/<int:task_id>", methods=["POST"])
def edit_task(task_id):
    t_title = request.form.get("title")
    t_desc = request.form.get("description")
    t_prio = request.form.get("priority")
    with get_db() as conn:
        conn.execute("UPDATE tasks SET title = ?, description = ?, priority = ? WHERE id = ?", (t_title, t_desc, t_prio, task_id))
        conn.commit()
    return redirect(request.referrer or "/")

@app.route("/update/<int:task_id>/<status>")
def update(task_id, status):
    with get_db() as conn:
        conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id)); conn.commit()
    return redirect(request.referrer or "/")

@app.route("/delete/<int:task_id>")
def delete(task_id):
    with get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,)); conn.commit()
    return redirect(request.referrer or "/")

@app.route("/admin/add_user", methods=["POST"])
def add_user():
    if session.get("p_control") != 1: return redirect("/")
    un, pw = request.form.get("new_username"), request.form.get("new_password")
    p_dash = 1 if request.form.get("p_dash") else 0
    p_arch = 1 if request.form.get("p_arch") else 0
    p_ctrl = 1 if request.form.get("p_ctrl") else 0
    with get_db() as conn:
        try: conn.execute("INSERT INTO users (username, password, p_dashboard, p_archive, p_control) VALUES (?, ?, ?, ?, ?)", (un, pw, p_dash, p_arch, p_ctrl)); conn.commit()
        except: pass
    return redirect("/?mode=control")

@app.route("/admin/edit_user/<int:user_id>", methods=["POST"])
def edit_user(user_id):
    if session.get("p_control") != 1: return redirect("/")
    pw = request.form.get("edit_password")
    p_dash = 1 if request.form.get("p_dash") else 0
    p_arch = 1 if request.form.get("p_arch") else 0
    p_ctrl = 1 if request.form.get("p_ctrl") else 0
    with get_db() as conn:
        if pw: conn.execute("UPDATE users SET password = ?, p_dashboard = ?, p_archive = ?, p_control = ? WHERE id = ?", (pw, p_dash, p_arch, p_ctrl, user_id))
        else: conn.execute("UPDATE users SET p_dashboard = ?, p_archive = ?, p_control = ? WHERE id = ?", (p_dash, p_arch, p_ctrl, user_id))
        conn.commit()
    return redirect("/?mode=control")

@app.route("/admin/delete_user/<int:user_id>")
def delete_user(user_id):
    if session.get("p_control") != 1: return redirect("/")
    with get_db() as conn:
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,)); conn.commit()
    return redirect("/?mode=control")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=7860)