"""Sleek dark glassmorphic QSS theme matching the reference Descargador Universal UI."""

DARK_THEME_QSS = """
QMainWindow, QDialog {
    background-color: #090C14;
    color: #F1F5F9;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QWidget {
    color: #E2E8F0;
    font-family: "Segoe UI", Arial, sans-serif;
}

/* Main glassmorphic cards */
QFrame#HeaderCard, QFrame#PlatformBarCard, QFrame#MainCard, QFrame#Card {
    background-color: rgba(15, 19, 30, 236);
    border: 1px solid rgba(148, 163, 184, 34);
    border-radius: 16px;
}

QFrame#PlatformBarCard {
    border-radius: 14px;
}

QLabel#AppTitle {
    font-size: 20px;
    font-weight: 700;
    color: #FFFFFF;
}

QLabel#AppSubtitle {
    font-size: 12px;
    color: #8E98B3;
}

QLabel#PlatformTitle {
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
}

QLabel#SectionHeader {
    font-size: 14px;
    font-weight: 700;
    color: #F8FAFC;
}

QLabel#FieldLabel {
    font-size: 12px;
    font-weight: 700;
    color: #E2E8F0;
}

QLabel#FieldHint {
    font-size: 12px;
    color: #7E88A3;
}

/* Status pills in header */
QLabel#VersionPill {
    background-color: #161B2A;
    color: #CBD5E1;
    border: 1px solid #2A3248;
    border-radius: 11px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#StatusGreenPill {
    background-color: rgba(16, 185, 129, 26);
    color: #34D399;
    border: 1px solid rgba(52, 211, 153, 80);
    border-radius: 11px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#StatusWarnPill {
    background-color: rgba(245, 158, 11, 26);
    color: #FBBF24;
    border: 1px solid rgba(251, 191, 36, 80);
    border-radius: 11px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}

/* Capability chips under platform title */
QLabel#FeatureChip {
    background-color: #141928;
    color: #CBD5E1;
    border: 1px solid #2B3350;
    border-radius: 11px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#FeatureChipHighlight {
    background-color: rgba(56, 189, 248, 22);
    color: #BAE6FD;
    border: 1px solid rgba(56, 189, 248, 95);
    border-radius: 11px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 600;
}

/* Standard buttons */
QPushButton {
    background-color: #161B2B;
    color: #E2E8F0;
    border: 1px solid #2A3248;
    border-radius: 9px;
    padding: 8px 15px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #1E2538;
    border-color: #3D4866;
}

QPushButton:pressed {
    background-color: #121726;
}

QPushButton:disabled {
    background-color: #121622;
    color: #55607B;
    border-color: #1E2436;
}

/* Vibrant crimson-pink CTA buttons (Actualizar motores / Descargar todo) */
QPushButton#PrimaryBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #F43F5E, stop:1 #E11D48);
    color: #FFFFFF;
    border: 1px solid #FB7185;
    border-radius: 9px;
    padding: 9px 20px;
    font-weight: 700;
}

QPushButton#PrimaryBtn:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FB7185, stop:1 #F43F5E);
}

QPushButton#PrimaryBtn:pressed {
    background-color: #BE123C;
}

QPushButton#PrimaryBtn:disabled {
    background-color: #3A1D28;
    color: #8E6472;
    border-color: #4D2433;
}

QPushButton#AccentBtn {
    background-color: rgba(14, 165, 164, 34);
    color: #5EEAD4;
    border: 1px solid rgba(45, 212, 191, 95);
    border-radius: 9px;
    padding: 8px 15px;
    font-weight: 600;
}

QPushButton#AccentBtn:hover {
    background-color: rgba(20, 184, 166, 55);
}

QPushButton#DangerBtn {
    background-color: rgba(225, 29, 72, 28);
    color: #FDA4AF;
    border: 1px solid rgba(244, 63, 94, 85);
    border-radius: 9px;
}

QPushButton#DangerBtn:hover {
    background-color: rgba(225, 29, 72, 52);
}

/* Account status pill button */
QPushButton#AccountPillBtn {
    background-color: #161B2B;
    color: #94A3B8;
    border: 1px solid #2A3248;
    border-radius: 14px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton#AccountPillBtn:hover {
    border-color: #475569;
    color: #F8FAFC;
}

/* Platform selector pills */
QPushButton#PlatformBtn {
    background-color: transparent;
    color: #CBD5E1;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#PlatformBtn:hover {
    background-color: rgba(255, 255, 255, 12);
    color: #FFFFFF;
}

QPushButton#PlatformBtn[active="true"] {
    background-color: rgba(225, 29, 72, 28);
    color: #FFFFFF;
    border: 1px solid rgba(244, 63, 94, 145);
    font-weight: 700;
}

/* 3-tab segmented control: Descargar / Procesos / Configuración */
QPushButton#SubTabBtn {
    background-color: #131826;
    color: #94A3B8;
    border: 1px solid #242B40;
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#SubTabBtn:hover {
    background-color: #1A2033;
    color: #E2E8F0;
}

QPushButton#SubTabBtn[active="true"] {
    background-color: #1B2133;
    color: #FFFFFF;
    font-weight: 700;
    border: 1px solid #303954;
    border-bottom: 3px solid #F43F5E;
}

/* Floating buttons inside the URL textarea */
QPushButton#OverlayBtn {
    background-color: #161C2C;
    color: #E2E8F0;
    border: 1px solid #2B344D;
    border-radius: 8px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton#OverlayBtn:hover {
    background-color: #212A42;
    border-color: #445275;
}

/* Pill-style toggle checkboxes (Compatibilidad máxima / Guardar miniatura / Metadatos) */
QCheckBox#PillCheck {
    background-color: #121725;
    color: #CBD5E1;
    border: 1px solid #262E45;
    border-radius: 9px;
    padding: 7px 13px;
    spacing: 8px;
    font-weight: 600;
}

QCheckBox#PillCheck:hover {
    border-color: #3D496B;
}

QCheckBox#PillCheck:checked {
    background-color: rgba(124, 58, 237, 36);
    color: #FFFFFF;
    border: 1px solid #8B5CF6;
}

QCheckBox#PillCheck::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #475569;
    background-color: #0B0F1A;
}

QCheckBox#PillCheck::indicator:checked {
    background-color: #8B5CF6;
    border-color: #A78BFA;
}

/* Audio y subtítulos summary bar */
QPushButton#AudioSubBar {
    background-color: #121726;
    border: 1px solid #252D44;
    border-radius: 11px;
    padding: 11px 14px;
    text-align: left;
    color: #E2E8F0;
}

QPushButton#AudioSubBar:hover {
    background-color: #171D30;
    border-color: #3B476B;
}

/* Inputs & dropdowns */
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox, QSpinBox {
    background-color: #0B0E17;
    color: #F1F5F9;
    border: 1px solid #242C42;
    border-radius: 10px;
    padding: 9px 12px;
    selection-background-color: #F43F5E;
}

QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border-color: #6366F1;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}

QComboBox QAbstractItemView {
    background-color: #131826;
    color: #F1F5F9;
    border: 1px solid #2E3752;
    selection-background-color: #F43F5E;
}

QTableWidget, QTreeWidget, QListWidget {
    background-color: #0B0E17;
    border: 1px solid #242C42;
    border-radius: 10px;
    gridline-color: #1B2133;
    alternate-background-color: #101522;
}

QHeaderView::section {
    background-color: #141928;
    color: #94A3B8;
    border: none;
    border-bottom: 1px solid #242C42;
    padding: 8px 10px;
    font-weight: 600;
}

QProgressBar {
    background-color: #181E2F;
    border: none;
    border-radius: 5px;
    height: 10px;
    text-align: center;
    color: #FFFFFF;
    font-size: 10px;
}

QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #F43F5E, stop:1 #8B5CF6);
    border-radius: 5px;
}

QGroupBox {
    border: 1px solid #242C42;
    border-radius: 12px;
    margin-top: 12px;
    padding: 14px 12px 12px 12px;
    font-weight: 700;
    color: #CBD5E1;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}
"""
