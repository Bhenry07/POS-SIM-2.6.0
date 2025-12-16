"""
POS Simulator Desktop GUI
Modern desktop interface for the POS Simulator with integrated web view and native controls
"""

import sys
import json
import threading
import time
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStatusBar, QTabWidget, QTextEdit, QGroupBox,
    QGridLayout, QSpinBox, QComboBox, QLineEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QSystemTrayIcon, QMenu, QAction, QSplitter, QFrame
)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QUrl
from PyQt5.QtGui import QIcon, QFont, QPalette, QColor
from PyQt5.QtWebEngineWidgets import QWebEngineView
import requests
import uvicorn


class ServerThread(QThread):
    """Thread to run the FastAPI server"""
    status_changed = pyqtSignal(str)
    
    def __init__(self, host='127.0.0.1', port=8090):
        super().__init__()
        self.host = host
        self.port = port
        self.server = None
        self.running = False
        
    def run(self):
        """Start the FastAPI server"""
        try:
            self.status_changed.emit(f"Starting server on {self.host}:{self.port}...")
            self.running = True
            
            config = uvicorn.Config(
                "app.main:app",
                host=self.host,
                port=self.port,
                log_level="info",
                reload=False,
            )
            self.server = uvicorn.Server(config)
            self.status_changed.emit(f"Server running on http://{self.host}:{self.port}")
            self.server.run()
        except Exception as e:
            self.status_changed.emit(f"Server error: {e}")
            self.running = False
    
    def stop(self):
        """Stop the server"""
        if self.server:
            self.status_changed.emit("Stopping server...")
            self.running = False
            self.server.should_exit = True


class StatsWidget(QWidget):
    """Widget to display system statistics"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QGridLayout()
        
        # Stats display
        self.labels = {
            'transactions': QLabel('0'),
            'tps': QLabel('0.0'),
            'cameras': QLabel('0/0'),
            'terminals': QLabel('0'),
        }
        
        # Style labels
        for label in self.labels.values():
            label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
            label.setAlignment(Qt.AlignCenter)
        
        # Add to grid
        row = 0
        layout.addWidget(QLabel("Total Transactions:"), row, 0)
        layout.addWidget(self.labels['transactions'], row, 1)
        row += 1
        layout.addWidget(QLabel("TPS:"), row, 0)
        layout.addWidget(self.labels['tps'], row, 1)
        row += 1
        layout.addWidget(QLabel("Cameras Active:"), row, 0)
        layout.addWidget(self.labels['cameras'], row, 1)
        row += 1
        layout.addWidget(QLabel("Terminals:"), row, 0)
        layout.addWidget(self.labels['terminals'], row, 1)
        
        self.setLayout(layout)
    
    def update_stats(self, stats):
        """Update statistics display"""
        if 'transactions' in stats:
            self.labels['transactions'].setText(str(stats['transactions']))
        if 'tps' in stats:
            self.labels['tps'].setText(f"{stats['tps']:.2f}")
        if 'cameras' in stats:
            active = stats['cameras'].get('active', 0)
            total = stats['cameras'].get('total', 0)
            self.labels['cameras'].setText(f"{active}/{total}")
        if 'terminals' in stats:
            self.labels['terminals'].setText(str(stats['terminals']))


class ControlPanel(QWidget):
    """Widget for control buttons and settings"""
    
    transaction_triggered = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Transaction controls
        tx_group = QGroupBox("Transaction Controls")
        tx_layout = QVBoxLayout()
        
        self.trigger_btn = QPushButton("🔥 Trigger Transaction")
        self.trigger_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                padding: 15px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.trigger_btn.clicked.connect(self.transaction_triggered.emit)
        tx_layout.addWidget(self.trigger_btn)
        
        # TPS control
        tps_layout = QHBoxLayout()
        tps_layout.addWidget(QLabel("TPS:"))
        self.tps_spin = QSpinBox()
        self.tps_spin.setRange(1, 100)
        self.tps_spin.setValue(5)
        tps_layout.addWidget(self.tps_spin)
        tx_layout.addLayout(tps_layout)
        
        tx_group.setLayout(tx_layout)
        layout.addWidget(tx_group)
        
        # Vertical selection
        vertical_group = QGroupBox("Vertical")
        vertical_layout = QVBoxLayout()
        
        self.vertical_combo = QComboBox()
        self.vertical_combo.addItems(['Banking', 'QSR', 'Retail'])
        vertical_layout.addWidget(self.vertical_combo)
        
        vertical_group.setLayout(vertical_layout)
        layout.addWidget(vertical_group)
        
        # Camera controls
        camera_group = QGroupBox("Camera Controls")
        camera_layout = QVBoxLayout()
        
        self.start_all_btn = QPushButton("▶️ Start All Cameras")
        self.start_all_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        camera_layout.addWidget(self.start_all_btn)
        
        self.stop_all_btn = QPushButton("⏹️ Stop All Cameras")
        self.stop_all_btn.setStyleSheet("background-color: #f44336; color: white; padding: 10px;")
        camera_layout.addWidget(self.stop_all_btn)
        
        camera_group.setLayout(camera_layout)
        layout.addWidget(camera_group)
        
        layout.addStretch()
        self.setLayout(layout)


class LogViewer(QWidget):
    """Widget to display logs"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 10pt;
            }
        """)
        layout.addWidget(self.log_text)
        
        # Clear button
        clear_btn = QPushButton("Clear Logs")
        clear_btn.clicked.connect(self.log_text.clear)
        layout.addWidget(clear_btn)
        
        self.setLayout(layout)
    
    def add_log(self, message):
        """Add a log message"""
        timestamp = time.strftime('%H:%M:%S')
        self.log_text.append(f"[{timestamp}] {message}")


class POSDesktopGUI(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.server_thread = None
        self.api_url = "http://127.0.0.1:8090"
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("POS Simulator - Desktop Control Center")
        self.setGeometry(100, 100, 1400, 900)
        
        # Set modern dark theme
        self.set_dark_theme()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Left panel - Controls and stats
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        left_panel.setMaximumWidth(350)
        
        # Title
        title = QLabel("POS Simulator")
        title.setStyleSheet("font-size: 24px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title)
        
        # Stats widget
        self.stats_widget = StatsWidget()
        left_layout.addWidget(self.stats_widget)
        
        # Control panel
        self.control_panel = ControlPanel()
        self.control_panel.transaction_triggered.connect(self.trigger_transaction)
        left_layout.addWidget(self.control_panel)
        
        main_layout.addWidget(left_panel)
        
        # Right panel - Tabs
        right_panel = QTabWidget()
        
        # Web view tab
        self.web_view = QWebEngineView()
        right_panel.addTab(self.web_view, "🌐 Web Interface")
        
        # Logs tab
        self.log_viewer = LogViewer()
        right_panel.addTab(self.log_viewer, "📋 Logs")
        
        main_layout.addWidget(right_panel)
        
        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")
        
        # Menu bar
        self.create_menu_bar()
        
        # System tray
        self.create_system_tray()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_stats)
        self.update_timer.start(2000)  # Update every 2 seconds
        
        # Auto-start server
        self.start_server()
    
    def set_dark_theme(self):
        """Apply dark theme to the application"""
        dark_stylesheet = """
            QMainWindow, QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QGroupBox {
                border: 1px solid #555;
                border-radius: 5px;
                margin-top: 10px;
                padding: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #1084d8;
            }
            QPushButton:pressed {
                background-color: #006cc1;
            }
            QSpinBox, QComboBox, QLineEdit {
                background-color: #3c3c3c;
                color: white;
                border: 1px solid #555;
                padding: 5px;
                border-radius: 3px;
            }
            QTabWidget::pane {
                border: 1px solid #555;
            }
            QTabBar::tab {
                background-color: #3c3c3c;
                color: white;
                padding: 8px 20px;
                border: 1px solid #555;
            }
            QTabBar::tab:selected {
                background-color: #0078d4;
            }
            QStatusBar {
                background-color: #1e1e1e;
                color: #ffffff;
            }
        """
        self.setStyleSheet(dark_stylesheet)
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        settings_action = QAction('Settings', self)
        file_menu.addAction(settings_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Server menu
        server_menu = menubar.addMenu('Server')
        
        start_action = QAction('Start Server', self)
        start_action.triggered.connect(self.start_server)
        server_menu.addAction(start_action)
        
        stop_action = QAction('Stop Server', self)
        stop_action.triggered.connect(self.stop_server)
        server_menu.addAction(stop_action)
        
        restart_action = QAction('Restart Server', self)
        restart_action.triggered.connect(self.restart_server)
        server_menu.addAction(restart_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_system_tray(self):
        """Create system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setToolTip('POS Simulator')
        
        # Tray menu
        tray_menu = QMenu()
        
        show_action = QAction('Show', self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        hide_action = QAction('Hide', self)
        hide_action.triggered.connect(self.hide)
        tray_menu.addAction(hide_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction('Quit', self)
        quit_action.triggered.connect(self.quit_application)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
    
    def start_server(self):
        """Start the FastAPI server"""
        if self.server_thread and self.server_thread.running:
            self.log_viewer.add_log("Server already running")
            return
        
        self.server_thread = ServerThread()
        self.server_thread.status_changed.connect(self.on_server_status)
        self.server_thread.start()
        
        # Wait and load web interface
        QTimer.singleShot(3000, lambda: self.web_view.load(QUrl(self.api_url)))
    
    def stop_server(self):
        """Stop the FastAPI server"""
        if self.server_thread:
            self.server_thread.stop()
            self.server_thread.wait()
            self.log_viewer.add_log("Server stopped")
    
    def restart_server(self):
        """Restart the FastAPI server"""
        self.stop_server()
        QTimer.singleShot(1000, self.start_server)
    
    def on_server_status(self, message):
        """Handle server status updates"""
        self.statusBar.showMessage(message)
        self.log_viewer.add_log(message)
    
    def update_stats(self):
        """Update statistics from API"""
        try:
            response = requests.get(f"{self.api_url}/api/system/status", timeout=1)
            if response.status_code == 200:
                data = response.json()
                self.stats_widget.update_stats(data)
        except Exception as e:
            pass  # Silently fail if server not ready
    
    def trigger_transaction(self):
        """Trigger a transaction via API"""
        try:
            tps = self.control_panel.tps_spin.value()
            response = requests.post(
                f"{self.api_url}/api/transactions/trigger",
                json={'tps': tps},
                timeout=5
            )
            if response.status_code == 200:
                self.log_viewer.add_log("Transaction triggered successfully")
            else:
                self.log_viewer.add_log(f"Failed to trigger transaction: {response.status_code}")
        except Exception as e:
            self.log_viewer.add_log(f"Error triggering transaction: {e}")
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About POS Simulator",
            "POS Simulator Desktop GUI\n\n"
            "Version 2.0.0\n\n"
            "Multi-Vertical Point of Sale Simulation Platform\n"
            "with integrated web interface and native controls."
        )
    
    def quit_application(self):
        """Quit the application"""
        self.stop_server()
        QApplication.quit()
    
    def closeEvent(self, event):
        """Handle window close event"""
        reply = QMessageBox.question(
            self,
            'Confirm Exit',
            'Are you sure you want to quit? The server will be stopped.',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.quit_application()
            event.accept()
        else:
            event.ignore()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("POS Simulator")
    
    # Set application style
    app.setStyle('Fusion')
    
    window = POSDesktopGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
