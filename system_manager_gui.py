"""
POS-Sim-UI System Manager GUI
Unified control center for managing server, watchdog, and monitoring system health
"""

import sys
import os
import json
import threading
import subprocess
import time
import requests
from pathlib import Path
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QGroupBox, QGridLayout,
    QMessageBox, QSystemTrayIcon, QMenu, QAction, QSplitter,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QUrl
from PyQt5.QtGui import QIcon, QFont, QColor, QTextCursor
from PyQt5.QtWebEngineWidgets import QWebEngineView
import psutil


class ProcessMonitorThread(QThread):
    """Thread to monitor server, watchdog, and MediaMTX processes"""
    status_update = pyqtSignal(dict)
    log_update = pyqtSignal(str, str)  # (source, message) - not used to avoid threading issues
    
    def __init__(self):
        super().__init__()
        self.running = True
        
    def run(self):
        while self.running:
            try:
                status = {
                    'server_running': False,
                    'server_pid': None,
                    'server_uptime': None,
                    'watchdog_running': False,
                    'watchdog_pid': None,
                    'watchdog_uptime': None,
                    'mediamtx_running': False,
                    'mediamtx_pid': None,
                    'mediamtx_uptime': None,
                    'server_responsive': False,
                    'last_check': datetime.now().strftime('%H:%M:%S')
                }
                
                # Check for server process
                for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
                    try:
                        cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                        proc_name = proc.info['name'].lower()
                        
                        if 'uvicorn' in cmdline and 'app.main:app' in cmdline:
                            status['server_running'] = True
                            status['server_pid'] = proc.info['pid']
                            uptime = time.time() - proc.info['create_time']
                            hours = int(uptime // 3600)
                            minutes = int((uptime % 3600) // 60)
                            status['server_uptime'] = f"{hours}h {minutes}m"
                        
                        if 'watchdog' in cmdline and 'server_watchdog.py' in cmdline:
                            status['watchdog_running'] = True
                            status['watchdog_pid'] = proc.info['pid']
                            uptime = time.time() - proc.info['create_time']
                            hours = int(uptime // 3600)
                            minutes = int((uptime % 3600) // 60)
                            status['watchdog_uptime'] = f"{hours}h {minutes}m"
                        
                        if 'mediamtx' in proc_name:
                            status['mediamtx_running'] = True
                            status['mediamtx_pid'] = proc.info['pid']
                            uptime = time.time() - proc.info['create_time']
                            hours = int(uptime // 3600)
                            minutes = int((uptime % 3600) // 60)
                            status['mediamtx_uptime'] = f"{hours}h {minutes}m"
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                
                # Check if server is responsive
                if status['server_running']:
                    try:
                        response = requests.get('http://localhost:8090', timeout=3)
                        status['server_responsive'] = response.status_code in [200, 302]
                    except:
                        status['server_responsive'] = False
                
                self.status_update.emit(status)
                
            except Exception as e:
                self.log_update.emit('error', f"Monitor error: {e}")
            
            time.sleep(2)  # Update every 2 seconds
    
    def stop(self):
        self.running = False


class LogReaderThread(QThread):
    """Thread to read and tail log files"""
    log_update = pyqtSignal(str, str)  # (log_type, message) - strings are thread-safe
    
    def __init__(self, log_file, log_type):
        super().__init__()
        self.log_file = Path(log_file)
        self.log_type = log_type
        self.running = True
        self.last_position = 0
        
    def run(self):
        while self.running:
            try:
                if self.log_file.exists():
                    with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
                        f.seek(self.last_position)
                        new_lines = f.readlines()
                        if new_lines:
                            for line in new_lines:
                                self.log_update.emit(self.log_type, line.strip())
                        self.last_position = f.tell()
            except Exception as e:
                pass  # Silently continue
            
            time.sleep(1)
    
    def stop(self):
        self.running = False


class SystemManagerGUI(QMainWindow):
    """Main GUI window for system management"""
    # Custom signal for thread-safe text appending
    append_text_signal = pyqtSignal(str, str)  # (log_type, message)
    
    def __init__(self):
        super().__init__()
        self.project_root = Path(__file__).parent
        self.venv_python = self.project_root / '.venv' / 'Scripts' / 'python.exe'
        self.mediamtx_exe = self.project_root / 'app' / 'services' / 'bin' / 'RTSP Helpers' / 'mediamtx.exe'
        
        self.server_process = None
        self.watchdog_process = None
        self.mediamtx_process = None
        self.monitor_thread = None
        self.log_threads = []
        
        # Connect our custom signal to the append method
        self.append_text_signal.connect(self._append_log_internal)
        
        self.init_ui()
        self.start_monitoring()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle('POS-Sim-UI System Manager')
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Header section
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Control panel
        control_panel = self.create_control_panel()
        main_layout.addWidget(control_panel)
        
        # Status panel
        status_panel = self.create_status_panel()
        main_layout.addWidget(status_panel)
        
        # Tabs for logs and monitoring
        tabs = self.create_tabs()
        main_layout.addWidget(tabs, stretch=1)
        
        # System tray
        self.create_system_tray()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.refresh_ui)
        self.update_timer.start(1000)
        
    def create_header(self):
        """Create header with title and status indicator"""
        header = QGroupBox()
        layout = QHBoxLayout()
        
        title = QLabel('POS-SIM-UI SYSTEM MANAGER')
        title_font = QFont('Segoe UI', 16, QFont.Bold)
        title.setFont(title_font)
        
        self.system_status_label = QLabel('● System Status: Checking...')
        status_font = QFont('Segoe UI', 12)
        self.system_status_label.setFont(status_font)
        
        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(self.system_status_label)
        
        header.setLayout(layout)
        return header
    
    def create_control_panel(self):
        """Create control buttons panel"""
        panel = QGroupBox('Control Panel')
        layout = QGridLayout()
        
        # Server controls
        self.btn_start_server = QPushButton('START SERVER')
        self.btn_start_server.clicked.connect(self.start_server)
        self.btn_start_server.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 10px; }")
        
        self.btn_stop_server = QPushButton('STOP SERVER')
        self.btn_stop_server.clicked.connect(self.stop_server)
        self.btn_stop_server.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 10px; }")
        self.btn_stop_server.setEnabled(False)
        
        self.btn_restart_server = QPushButton('RESTART SERVER')
        self.btn_restart_server.clicked.connect(self.restart_server)
        self.btn_restart_server.setStyleSheet("QPushButton { background-color: #FF9800; color: white; font-weight: bold; padding: 10px; }")
        
        # Watchdog controls
        self.btn_start_watchdog = QPushButton('START WATCHDOG')
        self.btn_start_watchdog.clicked.connect(self.start_watchdog)
        self.btn_start_watchdog.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-weight: bold; padding: 10px; }")
        
        self.btn_stop_watchdog = QPushButton('STOP WATCHDOG')
        self.btn_stop_watchdog.clicked.connect(self.stop_watchdog)
        self.btn_stop_watchdog.setStyleSheet("QPushButton { background-color: #9E9E9E; color: white; font-weight: bold; padding: 10px; }")
        self.btn_stop_watchdog.setEnabled(False)
        
        # MediaMTX controls
        self.btn_start_mediamtx = QPushButton('START RTSP')
        self.btn_start_mediamtx.clicked.connect(self.start_mediamtx)
        self.btn_start_mediamtx.setStyleSheet("QPushButton { background-color: #009688; color: white; font-weight: bold; padding: 10px; }")
        
        self.btn_stop_mediamtx = QPushButton('STOP RTSP')
        self.btn_stop_mediamtx.clicked.connect(self.stop_mediamtx)
        self.btn_stop_mediamtx.setStyleSheet("QPushButton { background-color: #795548; color: white; font-weight: bold; padding: 10px; }")
        self.btn_stop_mediamtx.setEnabled(False)
        
        self.btn_restart_mediamtx = QPushButton('RESTART RTSP')
        self.btn_restart_mediamtx.clicked.connect(self.restart_mediamtx)
        self.btn_restart_mediamtx.setStyleSheet("QPushButton { background-color: #FF5722; color: white; font-weight: bold; padding: 10px; }")
        
        # Combined controls
        self.btn_start_all = QPushButton('START ALL SERVICES')
        self.btn_start_all.clicked.connect(self.start_all)
        self.btn_start_all.setStyleSheet("QPushButton { background-color: #673AB7; color: white; font-weight: bold; padding: 12px; font-size: 14px; }")
        
        self.btn_stop_all = QPushButton('STOP ALL SERVICES')
        self.btn_stop_all.clicked.connect(self.stop_all)
        self.btn_stop_all.setStyleSheet("QPushButton { background-color: #607D8B; color: white; font-weight: bold; padding: 12px; font-size: 14px; }")
        
        # Quick actions
        self.btn_open_web = QPushButton('OPEN WEB UI')
        self.btn_open_web.clicked.connect(lambda: self.open_url('http://localhost:8090'))
        
        self.btn_view_logs = QPushButton('VIEW LOGS')
        self.btn_view_logs.clicked.connect(self.open_logs_folder)
        
        # Layout
        layout.addWidget(QLabel('Server:'), 0, 0)
        layout.addWidget(self.btn_start_server, 0, 1)
        layout.addWidget(self.btn_stop_server, 0, 2)
        layout.addWidget(self.btn_restart_server, 0, 3)
        
        layout.addWidget(QLabel('Watchdog:'), 1, 0)
        layout.addWidget(self.btn_start_watchdog, 1, 1)
        layout.addWidget(self.btn_stop_watchdog, 1, 2)
        
        layout.addWidget(QLabel('RTSP:'), 2, 0)
        layout.addWidget(self.btn_start_mediamtx, 2, 1)
        layout.addWidget(self.btn_stop_mediamtx, 2, 2)
        layout.addWidget(self.btn_restart_mediamtx, 2, 3)
        
        layout.addWidget(QLabel('Combined:'), 3, 0)
        layout.addWidget(self.btn_start_all, 3, 1, 1, 2)
        layout.addWidget(self.btn_stop_all, 3, 3)
        
        layout.addWidget(QLabel('Quick Actions:'), 4, 0)
        layout.addWidget(self.btn_open_web, 4, 1)
        layout.addWidget(self.btn_view_logs, 4, 2)
        
        panel.setLayout(layout)
        return panel
    
    def create_status_panel(self):
        """Create status display panel"""
        panel = QGroupBox('System Status')
        layout = QGridLayout()
        
        # Server status
        layout.addWidget(QLabel('Server:'), 0, 0)
        self.lbl_server_status = QLabel('NOT RUNNING')
        self.lbl_server_status.setStyleSheet("font-weight: bold; color: gray;")
        layout.addWidget(self.lbl_server_status, 0, 1)
        
        layout.addWidget(QLabel('PID:'), 0, 2)
        self.lbl_server_pid = QLabel('-')
        layout.addWidget(self.lbl_server_pid, 0, 3)
        
        layout.addWidget(QLabel('Uptime:'), 0, 4)
        self.lbl_server_uptime = QLabel('-')
        layout.addWidget(self.lbl_server_uptime, 0, 5)
        
        layout.addWidget(QLabel('Responsive:'), 0, 6)
        self.lbl_server_responsive = QLabel('UNKNOWN')
        self.lbl_server_responsive.setStyleSheet("color: gray;")
        layout.addWidget(self.lbl_server_responsive, 0, 7)
        
        # Watchdog status
        layout.addWidget(QLabel('Watchdog:'), 1, 0)
        self.lbl_watchdog_status = QLabel('NOT RUNNING')
        self.lbl_watchdog_status.setStyleSheet("font-weight: bold; color: gray;")
        layout.addWidget(self.lbl_watchdog_status, 1, 1)
        
        layout.addWidget(QLabel('PID:'), 1, 2)
        self.lbl_watchdog_pid = QLabel('-')
        layout.addWidget(self.lbl_watchdog_pid, 1, 3)
        
        layout.addWidget(QLabel('Uptime:'), 1, 4)
        self.lbl_watchdog_uptime = QLabel('-')
        layout.addWidget(self.lbl_watchdog_uptime, 1, 5)
        
        layout.addWidget(QLabel('Last Check:'), 1, 6)
        self.lbl_last_check = QLabel('-')
        layout.addWidget(self.lbl_last_check, 1, 7)
        
        # MediaMTX status
        layout.addWidget(QLabel('RTSP:'), 2, 0)
        self.lbl_mediamtx_status = QLabel('NOT RUNNING')
        self.lbl_mediamtx_status.setStyleSheet("font-weight: bold; color: gray;")
        layout.addWidget(self.lbl_mediamtx_status, 2, 1)
        
        layout.addWidget(QLabel('PID:'), 2, 2)
        self.lbl_mediamtx_pid = QLabel('-')
        layout.addWidget(self.lbl_mediamtx_pid, 2, 3)
        
        layout.addWidget(QLabel('Uptime:'), 2, 4)
        self.lbl_mediamtx_uptime = QLabel('-')
        layout.addWidget(self.lbl_mediamtx_uptime, 2, 5)
        
        layout.addWidget(QLabel('Port:'), 2, 6)
        self.lbl_mediamtx_port = QLabel('8554')
        layout.addWidget(self.lbl_mediamtx_port, 2, 7)
        
        panel.setLayout(layout)
        return panel
    
    def create_tabs(self):
        """Create tabbed interface for logs and monitoring"""
        tabs = QTabWidget()
        
        # Server output tab
        self.server_output = QTextEdit()
        self.server_output.setReadOnly(True)
        self.server_output.setFont(QFont('Consolas', 9))
        self.server_output.setStyleSheet("background-color: #1E1E1E; color: #D4D4D4;")
        tabs.addTab(self.server_output, 'Server Output')
        
        # Watchdog output tab
        self.watchdog_output = QTextEdit()
        self.watchdog_output.setReadOnly(True)
        self.watchdog_output.setFont(QFont('Consolas', 9))
        self.watchdog_output.setStyleSheet("background-color: #1E1E1E; color: #D4D4D4;")
        tabs.addTab(self.watchdog_output, 'Watchdog Log')
        
        # MediaMTX output tab
        self.mediamtx_output = QTextEdit()
        self.mediamtx_output.setReadOnly(True)
        self.mediamtx_output.setFont(QFont('Consolas', 9))
        self.mediamtx_output.setStyleSheet("background-color: #1E1E1E; color: #D4D4D4;")
        tabs.addTab(self.mediamtx_output, 'RTSP Output')
        
        # Transactions tab
        self.transactions_output = QTextEdit()
        self.transactions_output.setReadOnly(True)
        self.transactions_output.setFont(QFont('Consolas', 10))
        self.transactions_output.setStyleSheet("""
            QTextEdit {
                background-color: #0D1B2A; 
                color: #E8F5E9;
                padding: 10px;
                line-height: 1.4;
            }
        """)
        self.transactions_output.setLineWrapMode(QTextEdit.NoWrap)
        tabs.addTab(self.transactions_output, 'Transactions')
        
        # Alerts tab
        self.alerts_output = QTextEdit()
        self.alerts_output.setReadOnly(True)
        self.alerts_output.setFont(QFont('Consolas', 9))
        self.alerts_output.setStyleSheet("background-color: #2C1810; color: #FFB4AB;")
        tabs.addTab(self.alerts_output, 'Alerts & Errors')
        
        # System log tab
        self.system_log = QTextEdit()
        self.system_log.setReadOnly(True)
        self.system_log.setFont(QFont('Consolas', 9))
        self.system_log.setStyleSheet("background-color: #1E1E1E; color: #D4D4D4;")
        tabs.addTab(self.system_log, 'System Log')
        
        # Web UI tab
        web_widget = QWidget()
        web_layout = QVBoxLayout(web_widget)
        
        web_toolbar = QHBoxLayout()
        btn_refresh = QPushButton('REFRESH')
        btn_refresh.clicked.connect(lambda: self.web_view.reload())
        btn_home = QPushButton('HOME')
        btn_home.clicked.connect(lambda: self.web_view.load(QUrl('http://localhost:8090')))
        web_toolbar.addWidget(btn_refresh)
        web_toolbar.addWidget(btn_home)
        web_toolbar.addStretch()
        
        self.web_view = QWebEngineView()
        self.web_view.load(QUrl('http://localhost:8090'))
        
        web_layout.addLayout(web_toolbar)
        web_layout.addWidget(self.web_view)
        
        tabs.addTab(web_widget, 'Web UI')
        
        return tabs
    
    def create_system_tray(self):
        """Create system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(self.style().SP_ComputerIcon))
        
        tray_menu = QMenu()
        show_action = QAction("Show Manager", self)
        show_action.triggered.connect(self.show)
        quit_action = QAction("Exit", self)
        quit_action.triggered.connect(self.close_application)
        
        tray_menu.addAction(show_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
    
    def start_monitoring(self):
        """Start background monitoring"""
        self.monitor_thread = ProcessMonitorThread()
        self.monitor_thread.status_update.connect(self.update_status)
        self.monitor_thread.log_update.connect(self.append_log)
        self.monitor_thread.start()
        
        # Start log readers
        self.start_log_readers()
    
    def start_log_readers(self):
        """Start log file monitoring threads"""
        watchdog_log = self.project_root / 'Logs' / 'watchdog.log'
        if watchdog_log.exists():
            log_thread = LogReaderThread(watchdog_log, 'watchdog')
            log_thread.log_update.connect(self.append_log)
            log_thread.start()
            self.log_threads.append(log_thread)
    
    def update_status(self, status):
        """Update status display"""
        # Server status
        if status['server_running']:
            self.lbl_server_status.setText('RUNNING')
            self.lbl_server_status.setStyleSheet("color: green; font-weight: bold;")
            self.lbl_server_pid.setText(str(status['server_pid']))
            self.lbl_server_uptime.setText(status['server_uptime'])
            self.btn_start_server.setEnabled(False)
            self.btn_stop_server.setEnabled(True)
            
            if status['server_responsive']:
                self.lbl_server_responsive.setText('YES')
                self.lbl_server_responsive.setStyleSheet("color: green;")
            else:
                self.lbl_server_responsive.setText('NO')
                self.lbl_server_responsive.setStyleSheet("color: red;")
                self.append_log('alert', f"[{status['last_check']}] WARNING: Server not responding!")
        else:
            self.lbl_server_status.setText('NOT RUNNING')
            self.lbl_server_status.setStyleSheet("color: gray; font-weight: bold;")
            self.lbl_server_pid.setText('-')
            self.lbl_server_uptime.setText('-')
            self.lbl_server_responsive.setText('UNKNOWN')
            self.lbl_server_responsive.setStyleSheet("color: gray;")
            self.btn_start_server.setEnabled(True)
            self.btn_stop_server.setEnabled(False)
        
        # Watchdog status
        if status['watchdog_running']:
            self.lbl_watchdog_status.setText('ACTIVE')
            self.lbl_watchdog_status.setStyleSheet("color: green; font-weight: bold;")
            self.lbl_watchdog_pid.setText(str(status['watchdog_pid']))
            self.lbl_watchdog_uptime.setText(status['watchdog_uptime'])
            self.btn_start_watchdog.setEnabled(False)
            self.btn_stop_watchdog.setEnabled(True)
        else:
            self.lbl_watchdog_status.setText('NOT RUNNING')
            self.lbl_watchdog_status.setStyleSheet("color: gray; font-weight: bold;")
            self.lbl_watchdog_pid.setText('-')
            self.lbl_watchdog_uptime.setText('-')
            self.btn_start_watchdog.setEnabled(True)
            self.btn_stop_watchdog.setEnabled(False)
        
        self.lbl_last_check.setText(status['last_check'])
        
        # MediaMTX status
        if status['mediamtx_running']:
            self.lbl_mediamtx_status.setText('RUNNING')
            self.lbl_mediamtx_status.setStyleSheet("color: green; font-weight: bold;")
            self.lbl_mediamtx_pid.setText(str(status['mediamtx_pid']))
            self.lbl_mediamtx_uptime.setText(status['mediamtx_uptime'])
            self.btn_start_mediamtx.setEnabled(False)
            self.btn_stop_mediamtx.setEnabled(True)
        else:
            self.lbl_mediamtx_status.setText('NOT RUNNING')
            self.lbl_mediamtx_status.setStyleSheet("color: gray; font-weight: bold;")
            self.lbl_mediamtx_pid.setText('-')
            self.lbl_mediamtx_uptime.setText('-')
            self.btn_start_mediamtx.setEnabled(True)
            self.btn_stop_mediamtx.setEnabled(False)
        
        # Overall system status
        all_running = status['server_running'] and status['watchdog_running'] and status['mediamtx_running']
        
        if all_running and status['server_responsive']:
            self.system_status_label.setText('[OK] All Services Running')
            self.system_status_label.setStyleSheet("color: green; font-weight: bold;")
        elif status['server_running'] and status['server_responsive'] and status['watchdog_running']:
            self.system_status_label.setText('[WARNING] Running (No RTSP)')
            self.system_status_label.setStyleSheet("color: orange; font-weight: bold;")
        elif status['server_running'] and status['server_responsive']:
            self.system_status_label.setText('[WARNING] Server Running (No Watchdog)')
            self.system_status_label.setStyleSheet("color: orange; font-weight: bold;")
        elif status['server_running'] and not status['server_responsive']:
            self.system_status_label.setText('[ERROR] Server Frozen!')
            self.system_status_label.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.system_status_label.setText('[STOPPED] Services Stopped')
            self.system_status_label.setStyleSheet("color: gray; font-weight: bold;")
    
    def format_transaction_message(self, message):
        """Format transaction message for better readability"""
        try:
            # Try to parse transaction details from the message
            formatted = message
            
            # Check if it's a JSON transaction log
            if '{' in message and '}' in message:
                try:
                    # Extract JSON portion
                    json_start = message.index('{')
                    json_end = message.rindex('}') + 1
                    json_str = message[json_start:json_end]
                    data = json.loads(json_str)
                    
                    # Format nicely
                    lines = []
                    lines.append("=" * 70)
                    
                    if 'transaction_id' in data:
                        lines.append(f"  TRANSACTION #{data['transaction_id']}")
                    
                    if 'register_id' in data:
                        lines.append(f"  Register: {data['register_id']}")
                    
                    if 'timestamp' in data:
                        lines.append(f"  Time: {data['timestamp']}")
                    
                    if 'items' in data and isinstance(data['items'], list):
                        lines.append(f"  Items: {len(data['items'])}")
                        for idx, item in enumerate(data['items'][:3], 1):  # Show first 3 items
                            if isinstance(item, dict):
                                item_name = item.get('name', item.get('item', 'Unknown'))
                                price = item.get('price', item.get('amount', 0))
                                qty = item.get('quantity', 1)
                                lines.append(f"    {idx}. {item_name} x{qty} - ${price:.2f}")
                        if len(data['items']) > 3:
                            lines.append(f"    ... and {len(data['items']) - 3} more items")
                    
                    if 'subtotal' in data:
                        lines.append(f"  Subtotal: ${data['subtotal']:.2f}")
                    
                    if 'tax' in data:
                        lines.append(f"  Tax: ${data['tax']:.2f}")
                    
                    if 'total' in data or 'amount' in data:
                        total = data.get('total', data.get('amount', 0))
                        lines.append(f"  TOTAL: ${total:.2f}")
                    
                    if 'payment_method' in data or 'tender_type' in data:
                        method = data.get('payment_method', data.get('tender_type', 'N/A'))
                        lines.append(f"  Payment: {method}")
                    
                    if 'status' in data:
                        status = data['status']
                        status_icon = "✓" if status.lower() in ['completed', 'success', 'approved'] else "✗"
                        lines.append(f"  Status: {status_icon} {status}")
                    
                    lines.append("=" * 70)
                    
                    formatted = '\n'.join(lines)
                except (json.JSONDecodeError, ValueError):
                    # Not valid JSON, use original message
                    pass
            
            # If it's a simple transaction message, add visual separators
            elif 'transaction' in message.lower() or 'payment' in message.lower():
                formatted = f"━━━ {message} ━━━"
            
            return formatted
        except Exception:
            return message
    
    def append_log(self, log_type, message):
        """Append message to appropriate log window (thread-safe via signal)"""
        # Emit signal instead of directly modifying widgets (thread-safe)
        self.append_text_signal.emit(log_type, message)
    
    def _append_log_internal(self, log_type, message):
        """Internal method that actually appends to widgets (runs in GUI thread)"""
        try:
            timestamp = datetime.now().strftime('%H:%M:%S')
            
            # Check if message is transaction-related
            is_transaction = any(keyword in message.lower() for keyword in [
                'transaction', 'payment', 'amount', 'card', 'tender',
                'pos:', 'register', 'sale', 'purchase', 'checkout'
            ])
            
            if log_type == 'server':
                # If it's a transaction message, send to transactions tab with formatting
                if is_transaction:
                    formatted_transaction = self.format_transaction_message(message)
                    formatted_message = f"[{timestamp}]\n{formatted_transaction}"
                    self.transactions_output.append(formatted_message)
                    self.transactions_output.append("")  # Add blank line for spacing
                    # Only cleanup every 100 lines to reduce overhead
                    block_count = self.transactions_output.document().blockCount()
                    if block_count > 600 and block_count % 100 == 0:
                        # Use moveCursor to end and keep only visible portion
                        self.transactions_output.setMaximumBlockCount(500)
                else:
                    # Non-transaction messages go to server output
                    formatted_message = f"[{timestamp}] {message}"
                    self.server_output.append(formatted_message)
                    block_count = self.server_output.document().blockCount()
                    if block_count > 1100 and block_count % 100 == 0:
                        self.server_output.setMaximumBlockCount(1000)
                    
            elif log_type == 'watchdog':
                formatted_message = f"[{timestamp}] {message}"
                self.watchdog_output.append(formatted_message)
                # Also check for alerts
                if 'FREEZE DETECTED' in message or 'FAILED' in message or 'ERROR' in message:
                    self.alerts_output.append(formatted_message)
            
            elif log_type == 'mediamtx':
                formatted_message = f"[{timestamp}] {message}"
                self.mediamtx_output.append(formatted_message)
                # Check for errors
                if 'error' in message.lower() or 'failed' in message.lower():
                    self.alerts_output.append(formatted_message)
            
            elif log_type == 'transaction':
                # Direct transaction messages with formatting
                formatted_transaction = self.format_transaction_message(message)
                formatted_message = f"[{timestamp}]\n{formatted_transaction}"
                self.transactions_output.append(formatted_message)
                self.transactions_output.append("")  # Add blank line for spacing
                block_count = self.transactions_output.document().blockCount()
                if block_count > 600 and block_count % 100 == 0:
                    self.transactions_output.setMaximumBlockCount(500)
                    
            elif log_type == 'alert':
                formatted_message = f"[{timestamp}] {message}"
                self.alerts_output.append(formatted_message)
                
            elif log_type == 'system':
                formatted_message = f"[{timestamp}] {message}"
                self.system_log.append(formatted_message)
        except Exception as e:
            # Silently handle any GUI threading issues
            pass
    
    def start_server(self):
        """Start the web server"""
        try:
            self.append_log('system', 'Starting web server...')
            
            cmd = [
                str(self.venv_python),
                '-m', 'uvicorn',
                'app.main:app',
                '--host', '0.0.0.0',
                '--port', '8090'
            ]
            
            # Set UTF-8 encoding to prevent unicode errors on Windows
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            self.server_process = subprocess.Popen(
                cmd,
                cwd=str(self.project_root),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
            )
            
            self.append_log('system', f'Server started with PID: {self.server_process.pid}')
            
            # Start output reader thread
            threading.Thread(target=self.read_process_output, args=(self.server_process, 'server'), daemon=True).start()
            
        except Exception as e:
            self.append_log('alert', f'Failed to start server: {e}')
            QMessageBox.critical(self, 'Error', f'Failed to start server:\n{e}')
    
    def stop_server(self):
        """Stop the web server"""
        try:
            self.append_log('system', 'Stopping web server...')
            
            # Find and kill server processes
            killed = False
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if 'uvicorn' in cmdline and 'app.main:app' in cmdline:
                        proc.terminate()
                        proc.wait(timeout=5)
                        self.append_log('system', f'Stopped server process PID: {proc.info["pid"]}')
                        killed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    pass
            
            if not killed:
                self.append_log('system', 'No server process found to stop')
            
            self.server_process = None
            
        except Exception as e:
            self.append_log('alert', f'Error stopping server: {e}')
    
    def restart_server(self):
        """Restart the web server"""
        self.append_log('system', 'Restarting server...')
        self.stop_server()
        time.sleep(2)
        self.start_server()
    
    def start_watchdog(self):
        """Start the watchdog monitor"""
        try:
            self.append_log('system', 'Starting watchdog monitor...')
            
            cmd = [
                str(self.venv_python),
                'scripts/server_watchdog.py'
            ]
            
            # Set UTF-8 encoding to prevent unicode errors on Windows
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            self.watchdog_process = subprocess.Popen(
                cmd,
                cwd=str(self.project_root),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
            )
            
            self.append_log('system', f'Watchdog started with PID: {self.watchdog_process.pid}')
            
            # Start output reader thread
            threading.Thread(target=self.read_process_output, args=(self.watchdog_process, 'watchdog'), daemon=True).start()
            
        except Exception as e:
            self.append_log('alert', f'Failed to start watchdog: {e}')
            QMessageBox.critical(self, 'Error', f'Failed to start watchdog:\n{e}')
    
    def stop_watchdog(self):
        """Stop the watchdog monitor"""
        try:
            self.append_log('system', 'Stopping watchdog monitor...')
            
            # Find and kill watchdog processes
            killed = False
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if 'watchdog' in cmdline and 'server_watchdog.py' in cmdline:
                        proc.terminate()
                        proc.wait(timeout=5)
                        self.append_log('system', f'Stopped watchdog process PID: {proc.info["pid"]}')
                        killed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    pass
            
            if not killed:
                self.append_log('system', 'No watchdog process found to stop')
            
            self.watchdog_process = None
            
        except Exception as e:
            self.append_log('alert', f'Error stopping watchdog: {e}')
    
    def start_mediamtx(self):
        """Start MediaMTX RTSP server"""
        try:
            self.append_log('system', 'Starting MediaMTX RTSP server...')
            
            if not self.mediamtx_exe.exists():
                self.append_log('alert', f'MediaMTX not found at: {self.mediamtx_exe}')
                QMessageBox.warning(self, 'Not Found', f'MediaMTX not found at:\n{self.mediamtx_exe}')
                return
            
            # Change to MediaMTX directory so it finds config
            mediamtx_dir = self.mediamtx_exe.parent
            
            self.mediamtx_process = subprocess.Popen(
                [str(self.mediamtx_exe)],
                cwd=str(mediamtx_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
            )
            
            self.append_log('system', f'MediaMTX started with PID: {self.mediamtx_process.pid}')
            self.append_log('system', 'RTSP server available on rtsp://localhost:8554')
            
            # Start output reader thread
            threading.Thread(target=self.read_process_output, args=(self.mediamtx_process, 'mediamtx'), daemon=True).start()
            
        except Exception as e:
            self.append_log('alert', f'Failed to start MediaMTX: {e}')
            QMessageBox.critical(self, 'Error', f'Failed to start MediaMTX:\n{e}')
    
    def stop_mediamtx(self):
        """Stop MediaMTX RTSP server"""
        try:
            self.append_log('system', 'Stopping MediaMTX RTSP server...')
            
            # Find and kill MediaMTX processes
            killed = False
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if 'mediamtx' in proc.info['name'].lower():
                        proc.terminate()
                        proc.wait(timeout=5)
                        self.append_log('system', f'Stopped MediaMTX process PID: {proc.info["pid"]}')
                        killed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    pass
            
            if not killed:
                self.append_log('system', 'No MediaMTX process found to stop')
            
            self.mediamtx_process = None
            
        except Exception as e:
            self.append_log('alert', f'Error stopping MediaMTX: {e}')
    
    def restart_mediamtx(self):
        """Restart MediaMTX RTSP server"""
        self.append_log('system', 'Restarting MediaMTX...')
        self.stop_mediamtx()
        time.sleep(2)
        self.start_mediamtx()
    
    def start_all(self):
        """Start all services"""
        self.append_log('system', '========================================')
        self.append_log('system', 'Starting all services...')
        self.append_log('system', '========================================')
        self.start_mediamtx()
        time.sleep(2)
        self.start_server()
        time.sleep(3)
        self.start_watchdog()
        self.append_log('system', 'All services started!')
    
    def stop_all(self):
        """Stop all services"""
        self.append_log('system', '========================================')
        self.append_log('system', 'Stopping all services...')
        self.append_log('system', '========================================')
        self.stop_watchdog()
        time.sleep(1)
        self.stop_server()
        time.sleep(1)
        self.stop_mediamtx()
        self.append_log('system', 'All services stopped!')
    
    def read_process_output(self, process, log_type):
        """Read and display process output"""
        try:
            for line in iter(process.stdout.readline, ''):
                if line:
                    self.append_log(log_type, line.strip())
        except Exception as e:
            self.append_log('alert', f'Error reading {log_type} output: {e}')
    
    def open_url(self, url):
        """Open URL in default browser"""
        import webbrowser
        webbrowser.open(url)
        self.append_log('system', f'Opened {url} in browser')
    
    def open_logs_folder(self):
        """Open logs folder in file explorer"""
        logs_path = self.project_root / 'Logs'
        if sys.platform == 'win32':
            os.startfile(logs_path)
        else:
            subprocess.Popen(['xdg-open', logs_path])
        self.append_log('system', f'Opened logs folder: {logs_path}')
    
    def refresh_ui(self):
        """Periodic UI refresh"""
        pass  # Status updates come from monitor thread
    
    def closeEvent(self, event):
        """Handle window close event"""
        reply = QMessageBox.question(
            self,
            'Confirm Exit',
            'Do you want to stop all services and exit?',
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
        )
        
        if reply == QMessageBox.Yes:
            self.close_application()
            event.accept()
        elif reply == QMessageBox.No:
            # Just hide window, keep services running
            self.hide()
            self.tray_icon.showMessage(
                'System Manager',
                'Application minimized to system tray. Services continue running.',
                QSystemTrayIcon.Information,
                3000
            )
            event.ignore()
        else:
            event.ignore()
    
    def close_application(self):
        """Clean shutdown"""
        self.append_log('system', 'Shutting down System Manager...')
        
        # Stop monitoring
        if self.monitor_thread:
            self.monitor_thread.stop()
            self.monitor_thread.wait()
        
        # Stop log readers
        for thread in self.log_threads:
            thread.stop()
            thread.wait()
        
        # Ask about services
        reply = QMessageBox.question(
            self,
            'Stop Services?',
            'Stop all running services (Server & Watchdog)?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.stop_all()
            time.sleep(1)
        
        QApplication.quit()


def main():
    """Main entry point"""
    # Disable QtWebEngine cache to avoid cache errors
    os.environ['QTWEBENGINE_DISABLE_SANDBOX'] = '1'
    os.environ['QTWEBENGINE_CHROMIUM_FLAGS'] = '--disable-gpu --disable-software-rasterizer --disable-dev-shm-usage --disable-gpu-shader-disk-cache'
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    # Set application info
    app.setApplicationName('POS-Sim-UI System Manager')
    app.setOrganizationName('POS-Sim')
    
    # Create and show main window
    window = SystemManagerGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
