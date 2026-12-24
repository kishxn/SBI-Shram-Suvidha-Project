import base64
import csv
import io
import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from PySide6.QtCore import QEvent, QMarginsF, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QFont, QPageLayout, QPageSize, QPalette
from PySide6.QtWebEngineCore import QWebEngineDownloadRequest, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

STYLESHEET = """
QMainWindow, QWidget#RootCanvas, QWidget#PageLogin, QWidget#PageVat, QWidget#PagePdf {
    background-color: #FAFAFA;
    color: #333333;
    font-family: "Segoe UI", "Inter", sans-serif;
}

QLabel {
    color: #333333;
    background-color: transparent;
}

/* Cards & Panels */
QFrame#LoginCard {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
}

QFrame#ToolbarPanel {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
}

QFrame#TableCard, QFrame#WebViewCard {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
}

/* Typography */
QLabel#LoginTitle {
    color: #C62828;
    font-size: 24px;
    font-weight: 600;
}

QLabel#PdfPageTitle {
    color: #C62828;
    font-size: 20px;
    font-weight: 600;
}

QLabel#FieldLabel {
    color: #666666;
    font-size: 13px;
    font-weight: 500;
}

QLabel#PdfPill {
    background-color: #FFEBEE;
    color: #C62828;
    border: 1px solid #E57373;
    border-radius: 16px;
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 500;
}

QLabel#WebViewPlaceholder {
    color: #666666;
    font-size: 14px;
}

QLabel#LoginError {
    background-color: #FFEBEE;
    color: #B71C1C;
    border: 1px solid #E57373;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 13px;
}

/* Comboboxes */
QComboBox {
    background-color: #FFFFFF;
    color: #333333;
    border: 1px solid #E57373;
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 14px;
    min-height: 24px;
}

QComboBox:focus, QComboBox:on {
    border: 2px solid #C62828;
    color: #333333;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #333333;
    border: 1px solid #E57373;
    border-radius: 10px;
    selection-background-color: #FFEBEE;
    selection-color: #C62828;
    padding: 4px;
    outline: none;
}

QComboBox QAbstractItemView::item {
    color: #333333;
    padding: 6px 10px;
    border-radius: 6px;
}

QComboBox QAbstractItemView::item:hover,
QComboBox QAbstractItemView::item:selected {
    background-color: #FFEBEE;
    color: #C62828;
}

/* Buttons */
QPushButton#PrimaryButton {
    background-color: #C62828;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#PrimaryButton:hover {
    background-color: #B71C1C;
    color: #FFFFFF;
}

QPushButton#SecondaryButton {
    background-color: #FFFFFF;
    color: #C62828;
    border: 1px solid #E57373;
    border-radius: 10px;
    padding: 8px 16px;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#SecondaryButton:hover {
    background-color: #FFEBEE;
    color: #C62828;
}

QPushButton#SquareIconButton {
    background-color: #FFFFFF;
    color: #C62828;
    border: 1px solid #E57373;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    min-width: 36px;
    max-width: 36px;
    min-height: 36px;
    max-height: 36px;
}

QPushButton#SquareIconButton:hover {
    background-color: #FFEBEE;
    color: #C62828;
}

/* Data Table */
QTableWidget#VatTable {
    background-color: #FFFFFF;
    alternate-background-color: #FFF5F5;
    color: #333333;
    gridline-color: #E5E7EB;
    border: none;
    border-radius: 10px;
    font-size: 13px;
    selection-background-color: #FFEBEE;
    selection-color: #333333;
}

QTableWidget#VatTable::item {
    color: #333333;
    padding: 8px 12px;
}

QTableWidget#VatTable::item:hover {
    background-color: #FFEBEE;
    color: #333333;
}

QTableWidget#VatTable::item:selected {
    background-color: #FFEBEE;
    color: #C62828;
}

QHeaderView::section {
    background-color: #C62828;
    color: #FFFFFF;
    padding: 10px 12px;
    border: none;
    font-size: 13px;
    font-weight: 500;
}

/* Data Table Scroll Bars */
QTableWidget#VatTable QScrollBar:vertical {
    background: #F3F4F6;
    width: 14px;
    margin: 0px;
}

QTableWidget#VatTable QScrollBar:horizontal {
    background: #F3F4F6;
    height: 14px;
    margin: 0px;
}

QTableWidget#VatTable QScrollBar::handle:vertical {
    background: #E57373;
    border-radius: 5px;
    min-height: 30px;
    margin: 2px;
}

QTableWidget#VatTable QScrollBar::handle:horizontal {
    background: #E57373;
    border-radius: 5px;
    min-width: 30px;
    margin: 2px;
}

QTableWidget#VatTable QScrollBar::handle:hover {
    background: #C62828;
}

QTableWidget#VatTable QScrollBar::add-line,
QTableWidget#VatTable QScrollBar::sub-line {
    width: 0px;
    height: 0px;
}

QTableWidget#VatTable QScrollBar::add-page,
QTableWidget#VatTable QScrollBar::sub-page {
    background: transparent;
}
"""


LOGIN_URL = "https://www.mahagst.gov.in/login/vat"
COMBINED_WORK = "Challan Download + Payment Details"
PAYMENT_LIST_URL = "https://www.mahagst.gov.in/dashboard/payment-list"
PAYMENT_DETAILS_URL = (
    "https://www.mahagst.gov.in/dashboard/assessment-order-payments")

# Shram Suvidha Excel active sheet இல் இந்த columns மட்டுமே இருக்க வேண்டும்  # NEW
SHRAM_COLUMNS = [
    "Sn", "CIRCLE", "MODULE", "REGION", "BRANCH CODE", "BRANCH NAME", "LIN",
    "USER ID", "PASSWORD", "Acknowledgement Number", "Registration Number", "STATUS", "Count Of PDF",
]
# LIN வடிவம்: 3-7325-6528-7 (எண்கள் மற்றும் - மட்டும்)  # NEW
LIN_PATTERN = re.compile(r"[0-9]-[0-9]{4}-[0-9]{4}-[0-9]")

# ---------- Shram Suvidha process  # NEW ----------
SHRAM_LOGIN_URL = "https://shramsuvidha.gov.in/login"
SHRAM_REG_URL = "https://shramsuvidha.gov.in/registrationOsh"
# 3 முறை வரை மீண்டும் முயற்சி: HTML பக்கத்தில் வரும் "... is required" மற்றும் popup இல் வரும் "Invalid Captcha"
SHRAM_RETRY_ERRORS = ("username is required", "password is required",
                      "captcha is required", "invalid captcha")
# Popup இல் வரும் செய்தி: status இல் எழுதி வெளியேறு (retry இல்லை)
SHRAM_STOP_ERRORS = ("invalid username or password", "user not found")

# 1) Logout: <button class="dropdown-item ...">Logout</button> (user avatar dropdown க்குள்)
#    திரும்ப: "clicked" = Logout click ஆனது, "opened" = dropdown திறக்கப்பட்டது (மீண்டும் முயற்சி),
#             "none" = login ஆகவில்லை / Logout இல்லை
SHRAM_LOGOUT_JS = """
(function () {
    function findLogout() {
        var r = document.evaluate(
            "//button[contains(text(), 'Logout')] | //a[contains(text(), 'Logout')]",
            document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null);
        var el = r.singleNodeValue;
        if (!el) {
            var items = document.querySelectorAll('button, a');
            for (var i = 0; i < items.length; i++) {
                if ((items[i].textContent || '').trim().toLowerCase() === 'logout') {
                    el = items[i];
                    break;
                }
            }
        }
        return el;
    }

    var el = findLogout();
    if (el) {
        el.click();
        return 'clicked';
    }

    // Dropdown மூடியிருந்தால் avatar ஐ click செய்து திற
    var av = document.querySelector('.avatar img, .avatar-img, .avatar');
    var toggle = av ? av.closest('a, button') : null;
    if (toggle) {
        toggle.click();
        return 'opened';
    }
    return 'none';
})();
"""

# 1b) "Confirm Logout" window இல் உள்ள <button class="btn btn-danger">Logout</button>
SHRAM_LOGOUT_CONFIRM_JS = """
(function () {
    var items = document.querySelectorAll('button.btn-danger');
    for (var i = 0; i < items.length; i++) {
        var el = items[i];
        var visible = !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
        if (visible && (el.textContent || '').trim().toLowerCase() === 'logout') {
            el.click();
            return true;
        }
    }
    return false;
})();
"""

# ---------- registrationOsh பக்கம்: table, Action, PDF (blob) ----------
# பொதுவான helper: "Registration Number" header உள்ள table ஐக் கண்டுபிடி
SHRAM_TBL_HELPER = r"""
function norm(s) { return (s || '').replace(/\s+/g, ' ').trim().toLowerCase(); }
function findTable() {
    var tables = document.querySelectorAll('table');
    for (var i = 0; i < tables.length; i++) {
        var heads = tables[i].querySelectorAll('thead th, thead td');
        if (!heads.length) heads = tables[i].querySelectorAll('tr:first-child th');
        for (var j = 0; j < heads.length; j++) {
            if (norm(heads[j].textContent).indexOf('registration number') >= 0) {
                return {t: tables[i], heads: heads};
            }
        }
    }
    return null;
}
"""

# Blob (PDF) ஐப் பிடிக்கும் hook; window.open ஐ நிறுத்தி PDF viewer திறக்காமல் தடுக்கும்
SHRAM_HOOK_JS = r"""
(function () {
    if (window.__shramHooked) return true;
    window.__shramHooked = true;
    window.__shramBlob = null;
    window.__shramBlobUrl = '';
    var origCreate = URL.createObjectURL;
    URL.createObjectURL = function (obj) {
        var u = origCreate.apply(this, arguments);
        try {
            if (obj && obj.size > 0) {
                var ty = (obj.type || '').toLowerCase();
                var ok = ty.indexOf('pdf') >= 0 || ty === '' || ty.indexOf('octet') >= 0;
                var cur = window.__shramBlob;
                var curPdf = cur && (cur.type || '').toLowerCase().indexOf('pdf') >= 0;
                if (ok && (ty.indexOf('pdf') >= 0 || !curPdf)) {
                    window.__shramBlob = obj;
                    window.__shramBlobUrl = u;
                }
            }
        } catch (e) {}
        return u;
    };
    window.open = function (u) {
        window.__shramOpened = String(u || '');
        var loc = {};
        Object.defineProperty(loc, 'href', {
            get: function () { return window.__shramOpened; },
            set: function (v) { window.__shramOpened = String(v); }
        });
        var stub = {
            closed: false, focus: function () {}, close: function () {},
            document: {write: function () {}, writeln: function () {},
                       open: function () {}, close: function () {}}
        };
        Object.defineProperty(stub, 'location', {
            get: function () { return loc; },
            set: function (v) { window.__shramOpened = String(v); }
        });
        return stub;
    };
    return true;
})();
"""

# Table வரிசைகளைப் படி: Registration Number, Establishment Name
SHRAM_TABLE_JS = r"""
(function () {
    %HELPER%
    var out = {found: false, rows: [], regIdx: -1, nameIdx: -1, ackIdx: -1, notfound: false};
    var txt = norm(document.body.innerText);
    if (txt.indexOf('records not found') >= 0 || txt.indexOf('no records found') >= 0) {
        out.notfound = true;
    }
    var f = findTable();
    if (!f) return JSON.stringify(out);
    out.found = true;
    for (var j = 0; j < f.heads.length; j++) {
        var n = norm(f.heads[j].textContent);
        if (n.indexOf('registration number') >= 0 && out.regIdx < 0) out.regIdx = j;
        if (n.indexOf('establishment name') >= 0 && out.nameIdx < 0) out.nameIdx = j;
        if (n.indexOf('acknowledgement number') >= 0 && out.ackIdx < 0) out.ackIdx = j;
    }
    if (out.regIdx < 0 || out.nameIdx < 0) return JSON.stringify(out);
    var rows = f.t.querySelectorAll('tbody tr');
    for (var i = 0; i < rows.length; i++) {
        var cells = rows[i].children;
        if (cells.length <= Math.max(out.regIdx, out.nameIdx)) continue;
        out.rows.push({
            i: i,
            reg: (cells[out.regIdx].textContent || '').trim(),
            ack: (out.ackIdx >= 0 && cells.length > out.ackIdx) ? (cells[out.ackIdx].textContent || '').trim() : null,
            name: (cells[out.nameIdx].textContent || '').replace(/\s+/g, ' ').trim(),
            txt: (rows[i].textContent || '').replace(/\s+/g, ' ').trim().substring(0, 3000)
        });
    }
    return JSON.stringify(out);
})();
"""

# Table இன் "rows per page" select ஐ 100 ஆக மாற்று (10/20/50/100)
SHRAM_SIZE_JS = r"""
(function () {
    var sels = document.querySelectorAll('select');
    for (var i = 0; i < sels.length; i++) {
        var vals = [];
        for (var j = 0; j < sels[i].options.length; j++) vals.push(sels[i].options[j].value);
        if (vals.indexOf('100') >= 0 && vals.indexOf('10') >= 0) {
            if (sels[i].value === '100') return 'already';
            var setter = Object.getOwnPropertyDescriptor(
                HTMLSelectElement.prototype, 'value').set;
            setter.call(sels[i], '100');
            sels[i].dispatchEvent(new Event('input', {bubbles: true}));
            sels[i].dispatchEvent(new Event('change', {bubbles: true}));
            return 'changed';
        }
    }
    return 'none';
})();
"""

# அந்த வரிசையின் "Action" button ஐ click
SHRAM_ACTION_JS = r"""
(function () {
    %HELPER%
    document.body.click();   // திறந்திருக்கும் dropdown ஐ மூடு
    var f = findTable();
    if (!f) return 'no_table';
    var rows = f.t.querySelectorAll('tbody tr');
    var key = %KEY%;
    var tr = null;
    if (key) {
        // LIN உள்ள வரிசையை உரை மூலம் கண்டுபிடி (Generate க்குப் பிறகு table மாறினாலும் சரியாக இருக்கும்)
        for (var r = 0; r < rows.length; r++) {
            var nt = norm(rows[r].textContent).replace(/[\s\-]+/g, '');
            if (nt.indexOf(key) >= 0) { tr = rows[r]; break; }
        }
    }
    if (!tr) tr = rows[%IDX%];
    if (!tr) return 'no_row';
    var btn = null;
    var bs = tr.querySelectorAll('button');
    for (var i = 0; i < bs.length; i++) {
        if (norm(bs[i].textContent) === 'action') { btn = bs[i]; break; }
    }
    if (!btn) btn = tr.querySelector('.dropdown-toggle');
    if (!btn) return 'no_button';
    btn.scrollIntoView({block: 'center'});
    btn.click();
    return 'ok';
})();
"""

# Dropdown இல் %OPTION% (way1: "View Registration Application", way2: "Registration Certificate") ஐ click;
# அது இல்லையென்றால் %ALT% (way2: "Generate Certificate") ஐ click
SHRAM_ITEM_JS = r"""
(function () {
    var alt = %ALT%;
    function norm(s) { return (s || '').replace(/\s+/g, ' ').trim().toLowerCase(); }
    function vis(el) {
        return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    }
    function fire(el) {
        ['mousedown', 'mouseup'].forEach(function (n) {
            el.dispatchEvent(new MouseEvent(n, {bubbles: true, cancelable: true, view: window}));
        });
        el.click();
    }
    // dropdown / menu க்குள் (இல்லையெனில் பக்கம் முழுவதும்) உரை பொருந்தும் மிகச் சிறிய element
    function find(target) {
        if (!target) return null;
        var best = null, bestLen = 1e9;
        function consider(list) {
            for (var i = 0; i < list.length; i++) {
                var el = list[i];
                if (!vis(el)) continue;
                if (el.closest && el.closest('thead')) continue;
                var tx = norm(el.textContent);
                if (tx.indexOf(target) < 0) continue;
                if (tx.length < bestLen) { best = el; bestLen = tx.length; }
            }
        }
        var menus = document.querySelectorAll(
            '.dropdown-menu, [role=menu], .popover, .dropdown-content');
        for (var m = 0; m < menus.length; m++) consider(menus[m].querySelectorAll('*'));
        if (!best) {
            consider(document.querySelectorAll(
                'a, button, [role=button], [role=menuitem], .dropdown-item, li'));
        }
        if (!best) return null;
        return best.closest('a, button, [role=button], [role=menuitem], li') || best;
    }

    var el = find(%OPTION%);
    if (el) { fire(el); return 'opt'; }
    // விரும்பிய option இல்லையென்றால் மாற்று option (way2: "Generate Certificate")
    var el2 = find(alt);
    if (el2) { fire(el2); return 'alt'; }
    return '';
})();
"""

# Option கிடைக்காவிட்டால் தெரியும் dropdown உரைகளை status இல் காட்ட
SHRAM_MENU_DIAG_JS = r"""
(function () {
    var out = [];
    var menus = document.querySelectorAll('.dropdown-menu, [role=menu], .popover');
    for (var i = 0; i < menus.length; i++) {
        var m = menus[i];
        if (!(m.offsetWidth || m.offsetHeight || m.getClientRects().length)) continue;
        var kids = m.children.length ? m.children : [m];
        for (var j = 0; j < kids.length; j++) {
            var tx = (kids[j].textContent || '').replace(/\s+/g, ' ').trim();
            if (tx) out.push(tx.substring(0, 40));
        }
    }
    return out.length ? out.join(' | ') : 'no dropdown visible';
})();
"""

SHRAM_RESET_BLOB_JS = ("window.__shramBlob = null; window.__shramBlobUrl = ''; "
                       "window.__shramB64 = ''; window.__shramB64Done = false; "
                       "window.__shramOpened = ''; true;")

# பிடிபட்ட blob இன் அளவு|வகை
SHRAM_BLOB_INFO_JS = ("(function () { var b = window.__shramBlob; "
                      "return b ? ((b.size || 0) + '|' + (b.type || '')) : ''; })();")

# Blob ஐ base64 ஆக மாற்று
SHRAM_BLOB_READ_JS = r"""
(function () {
    var b = window.__shramBlob;
    window.__shramB64 = '';
    window.__shramB64Done = false;
    if (!b) { window.__shramB64Done = 'error'; return false; }
    var fr = new FileReader();
    fr.onload = function () {
        var s = String(fr.result || '');
        window.__shramB64 = s.substring(s.indexOf(',') + 1);
        window.__shramB64Done = true;
    };
    fr.onerror = function () { window.__shramB64Done = 'error'; };
    fr.readAsDataURL(b);
    return true;
})();
"""

# 2-5) radio2 click -> username -> password -> 6 எழுத்து/எண் captcha வரை காத்திரு -> Submit
SHRAM_LOGIN_JS = r"""
(function (uid, pwd) {
    window.__shramStatus = 'running';

    function visible(el) {
        return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    }
    function setVal(el, v) {
        var setter = Object.getOwnPropertyDescriptor(
            HTMLInputElement.prototype, 'value').set;
        setter.call(el, v);
        el.dispatchEvent(new Event('input', {bubbles: true}));
        el.dispatchEvent(new Event('change', {bubbles: true}));
    }
    function q(sel) {
        var els = document.querySelectorAll(sel);
        for (var i = 0; i < els.length; i++) {
            if (visible(els[i])) return els[i];
        }
        return null;
    }
    function clickSubmit() {
        var items = document.querySelectorAll('button, input[type=submit]');
        for (var i = 0; i < items.length; i++) {
            var el = items[i];
            var txt = (el.innerText || el.value || '').trim().toLowerCase();
            if (txt === 'submit' && visible(el)) {
                el.click();
                return true;
            }
        }
        return false;
    }

    function waitCaptcha() {
        var tries2 = 0;
        var codeTimer = setInterval(function () {
            tries2++;
            var c = q('input[placeholder="Enter Captcha"]');
            if (c) {
                if (!c.__shramFocused) {
                    c.click();
                    c.focus();
                    c.__shramFocused = true;
                    // small letters type / paste செய்தாலும் உடனே BIG letters ஆக மாற்று
                    var toUpper = function () {
                        var v = c.value || '';
                        var u = v.toUpperCase();
                        if (v !== u) {
                            var s = c.selectionStart, e = c.selectionEnd;
                            setVal(c, u);
                            try { c.setSelectionRange(s, e); } catch (x) {}
                        }
                    };
                    c.addEventListener('input', toUpper);
                    toUpper();
                }
                if (/^[A-Za-z0-9]{6}$/.test((c.value || '').trim())) {
                    clearInterval(codeTimer);
                    if (clickSubmit()) {
                        window.__shramStatus = 'done';
                    } else {
                        window.__shramStatus = 'submit_not_found';
                    }
                    return;
                }
            }
        }, 500);
    }

    var tries = 0;
    var radioDone = false;
    var timer = setInterval(function () {
        tries++;
        var radio = document.getElementById('radio2');
        var u = q('input[name="email"]');
        var p = q('input[name="password"]');

        // radio2 ஐ முதலில் click செய்; அடுத்த சுற்றில் புலங்களை நிரப்பு
        if (radio && !radioDone) {
            radio.click();
            if (!radio.checked) {
                radio.checked = true;
                radio.dispatchEvent(new Event('change', {bubbles: true}));
            }
            radioDone = true;
            return;
        }
        if (radioDone && u && p) {
            setVal(u, uid);
            setVal(p, pwd);
            window.__shramStatus = 'waiting_code';
            clearInterval(timer);
            waitCaptcha();
            return;
        }
        if (tries > 60) {  // 30 வினாடி
            window.__shramStatus = 'timeout';
            clearInterval(timer);
        }
    }, 500);
})(%UID%, %PWD%);
"""

# Captcha புலத்தை focus செய்ய
SHRAM_FOCUS_JS = """
(function () {
    var els = document.querySelectorAll('input[placeholder="Enter Captcha"]');
    for (var i = 0; i < els.length; i++) {
        var el = els[i];
        if (el.offsetWidth || el.offsetHeight || el.getClientRects().length) {
            if (document.activeElement !== el) {
                el.scrollIntoView({block: 'center'});
                el.focus();
            }
            return true;
        }
    }
    return false;
})();
"""

# Submit க்குப் பிறகு: error செய்தி (HTML / popup) மற்றும் தற்போதைய URL
SHRAM_RESULT_JS = """
(function () {
    var out = {err: '', url: location.href};
    var phrases = %PHRASES%;
    var txt = (document.body.innerText || '');
    var low = txt.toLowerCase();
    for (var i = 0; i < phrases.length; i++) {
        var k = low.indexOf(phrases[i]);
        if (k >= 0) {
            out.err = txt.substr(k, phrases[i].length);
            break;
        }
    }
    return JSON.stringify(out);
})();
"""

# Excel active sheet இல் இந்த columns மட்டுமே இருக்க வேண்டும்
EXCEL_COLUMNS = [
    "Sn", "Handle person", "Branch Code", "Branch Name", "TIN", "User id",
    "Password", "Transaction Start Date", "Transaction End Date", "FY",
    "Returns Download Status", "Challan Download Status",
    "AO Details",
]

# Browser க்குள் ஓடும் JavaScript. %UID% / %PWD% பின்னர் மாற்றப்படும்
LOGIN_JS = """
(function (uid, pwd) {
    window.__vatStatus = 'running';

    function visible(el) {
        return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    }

    function setVal(el, v) {
        var setter = Object.getOwnPropertyDescriptor(
            HTMLInputElement.prototype, 'value').set;
        setter.call(el, v);
        el.dispatchEvent(new Event('input', {bubbles: true}));
        el.dispatchEvent(new Event('change', {bubbles: true}));
    }

    function findInput(label) {
        var key = label.toLowerCase();
        var inputs = document.querySelectorAll('input');
        for (var i = 0; i < inputs.length; i++) {
            var el = inputs[i];
            var names = [el.placeholder, el.getAttribute('aria-label'),
                         el.title, el.name, el.id];
            for (var j = 0; j < names.length; j++) {
                if (names[j] && names[j].toLowerCase() === key && visible(el)) {
                    return el;
                }
            }
        }
        return null;
    }

    function clickByText(text) {
        var items = document.querySelectorAll(
            'button, a, input[type=button], input[type=submit]');
        for (var i = 0; i < items.length; i++) {
            var el = items[i];
            var txt = (el.innerText || el.value || '').trim().toLowerCase();
            if (txt === text && visible(el)) {
                el.click();
                return true;
            }
        }
        return false;
    }

    // Title "Instructions" உள்ள, தெரியும் modal ஐக் கண்டுபிடி
    function findInstructionsModal() {
        var mods = document.querySelectorAll('.modal');
        for (var m = 0; m < mods.length; m++) {
            if (!visible(mods[m])) continue;
            var t = mods[m].querySelector('.modal-title');
            if (t && t.innerText.trim().toLowerCase() === 'instructions') {
                return mods[m];
            }
        }
        return null;
    }

    // அந்த modal இன் footer இல் உள்ள Ok ஐ click செய்
    function clickModalOk(md) {
        var bs = md.querySelectorAll('.modal-footer button');
        for (var j = 0; j < bs.length; j++) {
            if ((bs[j].innerText || '').trim().toLowerCase() === 'ok') {
                bs[j].click();
                return true;
            }
        }
        return false;
    }

    function waitCode() {
        var tries2 = 0;
        var codeTimer = setInterval(function () {
            tries2++;
            var c = findInput('Enter security code');
            if (c) {
                if (!c.__vatFocused) {
                    c.click();
                    c.focus();
                    c.__vatFocused = true;
                }
                if (/^\\d{2}$/.test(c.value)) {
                    clearInterval(codeTimer);
                    if (clickByText('log in')) {
                        window.__vatStatus = 'done';
                    } else {
                        window.__vatStatus = 'login_not_found';
                    }
                    return;
                }
            }
        }, 500);
    }

    var tries = 0;
    var okClicked = false;
    var clickTry = 0;
    var timer = setInterval(function () {
        tries++;
        var md = findInstructionsModal();

        // 1) Instructions window வரும் வரை காத்திரு (30 x 0.5 = 15 வினாடி)
        if (!okClicked) {
            if (md) {
                okClicked = clickModalOk(md);
                clickTry = tries;
            } else if (tries > 30) {
                window.__vatStatus = 'no_instructions';
                clearInterval(timer);
            }
            return;
        }

        // 2) Ok click ஆன பிறகு window மறையும் வரை காத்திரு (அதிகபட்சம் 5 வினாடி)
        if (md && tries - clickTry < 10) return;

        var u = findInput('Enter username');
        var p = findInput('Enter password');
        if (u && p) {
            setVal(u, uid);
            setVal(p, pwd);
            window.__vatStatus = 'waiting_code';
            clearInterval(timer);
            waitCode();
            return;
        }
        if (tries > 80) {
            window.__vatStatus = 'timeout';
            clearInterval(timer);
        }
    }, 500);
})(%UID%, %PWD%);
"""


# Security code புலத்தை focus செய்ய (ஏற்கனவே focus இல் இருந்தால் எதுவும் செய்யாது)
FOCUS_CODE_JS = """
(function () {
    var inputs = document.querySelectorAll('input');
    for (var i = 0; i < inputs.length; i++) {
        var el = inputs[i];
        var names = [el.placeholder, el.getAttribute('aria-label'),
                     el.title, el.name, el.id];
        for (var j = 0; j < names.length; j++) {
            if (names[j] && names[j].toLowerCase() === 'enter security code' &&
                (el.offsetWidth || el.offsetHeight || el.getClientRects().length)) {
                if (document.activeElement !== el) {
                    el.scrollIntoView({block: 'center'});
                    el.focus();
                }
                return true;
            }
        }
    }
    return false;
})();
"""

# Log In க்குப் பிறகு வரும் "ठीक आहे" popup ஐ click செய்ய
OK2_JS = """
(function () {
    var items = document.querySelectorAll(
        'button, a, input[type=button], input[type=submit]');
    for (var i = 0; i < items.length; i++) {
        var el = items[i];
        var txt = (el.innerText || el.value || '').trim();
        var vis = !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
        if (txt === 'ठीक आहे' && vis) {
            el.click();
            return true;
        }
    }
    return false;
})();
"""


# Log In click க்குப் பிறகு: error செய்தி / Instructions modal / "ठीक आहे" கண்டறிய
LOGIN_RESULT_JS = """
(function () {
    function vis(el) {
        return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    }
    var out = {err: '', modal: false, ok: false};

    // 1a) Type 2: சிவப்பு toast popup - உள்ளே என்ன செய்தி இருந்தாலும் அப்படியே எடு
    var toasts = document.querySelectorAll(
        '.pr-toast-danger.pr-toast-show .pr-toast-msg');
    for (var q = 0; q < toasts.length; q++) {
        var tm = (toasts[q].innerText || toasts[q].textContent || '').trim();
        if (tm) {
            out.err = tm;
            break;
        }
    }

    // 1b) Type 1: பக்கத்துக்குள் வரும் செய்தி (case-insensitive, substring)
    if (!out.err) {
        var phrases = [
            'enter valid security code',
            'invalid username/password'
        ];
        var txt = (document.body.innerText || '');
        var low = txt.toLowerCase();
        for (var i = 0; i < phrases.length; i++) {
            var k = low.indexOf(phrases[i]);
            if (k >= 0) {
                out.err = txt.substr(k, phrases[i].length);
                break;
            }
        }
    }

    // 2) Instructions modal இருந்தால் அதன் Ok ஐ click செய்
    var mods = document.querySelectorAll('.modal');
    for (var m = 0; m < mods.length; m++) {
        var md = mods[m];
        if (!vis(md)) continue;
        var t = md.querySelector('.modal-title');
        if (!t || t.innerText.trim().toLowerCase() !== 'instructions') continue;
        var bs = md.querySelectorAll('.modal-footer button');
        for (var j = 0; j < bs.length; j++) {
            if ((bs[j].innerText || '').trim().toLowerCase() === 'ok') {
                bs[j].click();
                out.modal = true;
                break;
            }
        }
    }

    // 3) Login success: "ठीक आहे" பட்டன் தெரிகிறதா
    var items = document.querySelectorAll(
        'button, a, input[type=button], input[type=submit]');
    for (var n = 0; n < items.length; n++) {
        var el = items[n];
        if ((el.innerText || el.value || '').trim() === 'ठीक आहे' && vis(el)) {
            out.ok = true;
            break;
        }
    }
    return JSON.stringify(out);
})();
"""


# Website இன் சொந்த Logout link/button ஐ click செய்ய
LOGOUT_CLICK_JS = """
(function () {
    var els = document.querySelectorAll(
        'a, button, input[type=button], input[type=submit]');
    for (var i = 0; i < els.length; i++) {
        var el = els[i];
        var href = (el.getAttribute('href') || '').toLowerCase();
        var txt = (el.innerText || el.value || '').trim().toLowerCase();
        if (href.indexOf('/logout') >= 0 || txt === 'logout' ||
            txt === 'log out' || txt === 'sign out') {
            el.click();
            return true;
        }
    }
    return false;
})();
"""

# exe (PyInstaller) அல்லது .py கோப்பு இருக்கும் folder = base folder
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
# எல்லாம் <base>\VAT க்குள்:
#   VAT\Output\ChallanDownload   - PDF கோப்புகள்
#   VAT\Setting                   - data.tmp, name.txt, setting.txt
#   VAT\Input                     - load செய்த எல்லா CSV கோப்புகள்
VAT_DIR = os.path.join(APP_DIR, "VAT")
VAT_OUTPUT_DIR = os.path.join(VAT_DIR, "Output")   # VAT இன் "Open Output" இதைத் திறக்கும்
APP_TITLE = "DN & Associates"                     # window title இன் முன்னொட்டு
DOWNLOAD_DIR = os.path.join(VAT_DIR, "Output", "ChallanDownload")
SETTING_DIR = os.path.join(VAT_DIR, "Setting")
INPUT_DIR = os.path.join(VAT_DIR, "Input")
PAYMENT_DIR = os.path.join(VAT_DIR, "Output", "PaymentDetails")
for _d in (DOWNLOAD_DIR, SETTING_DIR, INPUT_DIR, PAYMENT_DIR):
    try:
        os.makedirs(_d, exist_ok=True)
    except OSError:
        pass  # பிறகு சேமிக்கும்போது மீண்டும் முயற்சிக்கப்படும்
# Datagrid தரவு (கடைசி CSV பெயர்): VAT\Setting\data.tmp
DATA_FILE = os.path.join(SETTING_DIR, "data.tmp")
# Form text size சேமிக்கும் இடம்: VAT\Setting\setting.txt
SETTING_FILE = os.path.join(SETTING_DIR, "setting.txt")
# Login page இல் வரும் user பெயர்கள் (ஒரு வரிக்கு ஒரு பெயர்): Setting\name.txt
NAME_FILE = os.path.join(SETTING_DIR, "name.txt")

# Shram Suvidha folders  # NEW
#   ShramSuvidha\Input   - load செய்த CSV கோப்புகள்
#   ShramSuvidha\Output  - output கோப்புகள்
#   ShramSuvidha\Setting - data.tmp
SHRAM_DIR = os.path.join(APP_DIR, "ShramSuvidha")
SHRAM_INPUT_DIR = os.path.join(SHRAM_DIR, "Input")
SHRAM_OUTPUT_DIR = os.path.join(SHRAM_DIR, "Output")
SHRAM_SETTING_DIR = os.path.join(SHRAM_DIR, "Setting")
SHRAM_DATA_FILE = os.path.join(SHRAM_SETTING_DIR, "data.tmp")
for _d in (SHRAM_INPUT_DIR, SHRAM_OUTPUT_DIR, SHRAM_SETTING_DIR):
    try:
        os.makedirs(_d, exist_ok=True)
    except OSError:
        pass
FONT_STEP = 1
FONT_MIN = 6
FONT_MAX = 40

# Table இல் "Date" column இன் தேதி மற்றும் Order No. ஐப் படிக்க
ROWS_JS = r"""
(function () {
    var tables = document.querySelectorAll('table');
    for (var t = 0; t < tables.length; t++) {
        var hs = tables[t].querySelectorAll('thead th, thead td');
        var dIdx = -1, oIdx = -1, uIdx = -1;
        for (var i = 0; i < hs.length; i++) {
            var h = hs[i].textContent.replace(/\s+/g, ' ').trim().toLowerCase();
            if (h === 'date') dIdx = i;
            if (h.indexOf('order no') === 0) oIdx = i;
            if (h.indexOf('urn') === 0 && uIdx < 0) uIdx = i;
        }
        if (dIdx < 0) continue;
        var rows = tables[t].querySelectorAll('tbody tr');
        var out = [];
        for (var r = 0; r < rows.length; r++) {
            var tds = rows[r].querySelectorAll('td');
            if (tds.length <= dIdx) continue;
            var txt = tds[dIdx].textContent.replace(/\s+/g, '');
            var m = txt.match(/^(\d{2})-(\d{2})-(\d{4})$/);
            if (!m) continue;
            var href = '';
            var links = rows[r].querySelectorAll('a');
            for (var k = 0; k < links.length; k++) {
                var lt = (links[k].textContent || '').trim().toLowerCase();
                if (lt === 'challan' && links[k].href) { href = links[k].href; break; }
            }
            out.push({
                row: r,
                date: parseInt(m[3] + m[2] + m[1], 10),
                order: oIdx >= 0 ? tds[oIdx].textContent.trim() : ('row' + r),
                urn: (uIdx >= 0 && tds[uIdx]) ? tds[uIdx].textContent.trim() : '',
                href: href
            });
        }
        var nx = '';
        var nl = document.querySelector('a[rel="next"]');
        if (!nl) {
            var as = document.querySelectorAll('.pagination a');
            for (var a = 0; a < as.length; a++) {
                var tx = (as[a].textContent || '').trim().toLowerCase();
                if (tx.indexOf('next') >= 0 || tx === '\u203a' || tx === '\u00bb') { nl = as[a]; break; }
            }
        }
        if (nl && nl.href) nx = nl.href;
        return JSON.stringify({rows: out, next: nx});
    }
    return null;
})();
"""

# குறிப்பிட்ட row இல் உள்ள Challan button ஐ click செய்ய
CHALLAN_JS = """
(function (r) {
    var rows = document.querySelectorAll('table tbody tr');
    if (!rows[r]) return false;
    var btns = rows[r].querySelectorAll('button, a, input[type=button]');
    for (var i = 0; i < btns.length; i++) {
        var t = (btns[i].innerText || btns[i].value || '').trim().toLowerCase();
        if (t === 'challan') {
            btns[i].click();
            return true;
        }
    }
    return false;
})(%ROW%);
"""

# Website இன் "Something Went Wrong" பிழைப் பக்கமா என்று பார்க்க
ERROR_PAGE_JS = """
(function () {
    var t = (document.body && (document.body.innerText || document.body.textContent)) || '';
    return /something went wrong/i.test(t);
})();
"""

# Challan பகுதியின் எழுத்தை எடு (இல்லையென்றால் காலி) - print க்கு முன் சரிபார்க்க
CHALLAN_TEXT_JS = """
(function () {
    var b = document.querySelector('.printpmtreceipt');
    if (!b) return '';
    return (b.innerText || b.textContent || '');
})();
"""

# Challan பகுதியை மட்டும் வைத்து மற்றவற்றை நீக்க
ISOLATE_JS = """
(function () {
    // "Print Challan" button செய்வதையே இங்கும் செய்: .printpmtreceipt உள்ளடக்கம்
    // (nottoshowinprintcls தவிர்த்து) + Arial font + 20px margin, வேறு CSS எதுவும் இல்லை
    var box = document.querySelector('.printpmtreceipt');
    if (!box) return false;
    var c = box.cloneNode(true);
    var junk = c.querySelectorAll('.nottoshowinprintcls');
    for (var i = 0; i < junk.length; i++) junk[i].remove();
    var html = '<html><head><title>Challan</title>' +
        '<style>body{font-family: Arial; margin:20px;}</style>' +
        '</head><body>' + c.innerHTML + '</body></html>';
    document.open();
    document.write(html);
    document.close();
    return true;
})();
"""

# table கிடைக்காத போது காரணம் அறிய
# assessment-order-payments பக்கத்தின் table (Sl No. ... Action) ஐப் படிக்க
PAYMENT_TABLE_JS = r"""
(function () {
    function txt(el) {
        return (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim();
    }
    var tables = document.querySelectorAll('table');
    for (var t = 0; t < tables.length; t++) {
        var ths = tables[t].querySelectorAll('thead th, thead td');
        var headers = [];
        for (var i = 0; i < ths.length; i++) headers.push(txt(ths[i]));
        var low = headers.map(function (h) { return h.toLowerCase(); });
        if (low.indexOf('sl no.') < 0 || low.indexOf('order no.') < 0) continue;

        var rows = [], links = [], empty = false;
        var trs = tables[t].querySelectorAll('tbody tr');
        for (var r = 0; r < trs.length; r++) {
            var tds = trs[r].querySelectorAll('td');
            if (tds.length === 1 && /no records found/i.test(txt(tds[0]))) {
                empty = true;
                continue;
            }
            if (tds.length < 2) continue;
            var row = [];
            for (var c = 0; c < tds.length; c++) row.push(txt(tds[c]));
            rows.push(row);
            var lk = '';
            var bs = trs[r].querySelectorAll('a, button');
            for (var b = 0; b < bs.length; b++) {
                if (txt(bs[b]).toLowerCase() === 'challan' && bs[b].href) { lk = bs[b].href; break; }
            }
            links.push(lk);
        }
        var pg = 1, nx = '';
        var act = document.querySelector('.pagination .page-item.active .page-link');
        if (act && /^\d+$/.test(txt(act))) pg = parseInt(txt(act), 10);
        var nl = document.querySelector('.pagination a[rel="next"]');
        if (nl && nl.href) nx = nl.href;
        return JSON.stringify({found: true, headers: headers, rows: rows, links: links, empty: empty, page: pg, next: nx});
    }
    return JSON.stringify({found: false});
})();
"""

DIAG_JS = """
(function () {
    var ts = document.querySelectorAll('table');
    var heads = [];
    if (ts.length) {
        var hs = ts[0].querySelectorAll('th, thead td');
        for (var i = 0; i < hs.length; i++) heads.push(hs[i].innerText.trim());
    }
    return 'URL: ' + location.href + '\\nTables: ' + ts.length +
           '\\nIframes: ' + document.querySelectorAll('iframe').length +
           '\\nHeaders: ' + heads.join(' | ') +
           '\\nRows: ' + (ts.length ? ts[0].querySelectorAll('tbody tr').length : 0) +
           '\\nFirstRow: ' + (ts.length && ts[0].querySelector('tbody tr') ?
               ts[0].querySelector('tbody tr').innerText.replace(/\\s+/g, ' ').trim() : '');
})();
"""




def load_names():
    # None = கோப்பு இல்லை; [] = கோப்பில் பெயர் இல்லை; இல்லையெனில் பெயர் பட்டியல்
    text = None
    for enc in ("utf-8-sig", "cp1252"):
        try:
            with open(NAME_FILE, "r", encoding=enc) as f:
                text = f.read()
            break
        except UnicodeDecodeError:
            continue
        except OSError:
            return None
    if text is None:
        return None
    names, seen = [], set()
    for line in text.splitlines():
        n = " ".join(line.split())  # முன்/பின் இடைவெளி நீக்கு
        if n and n.lower() not in seen:  # காலி வரி, மீண்டும் வரும் பெயர் தவிர்
            seen.add(n.lower())
            names.append(n)
    return names


TABLE_MAX_RATIO = 0.65    # table card அதிகபட்சம் சாளர அகலத்தில் இவ்வளவு
WEBVIEW_MIN_WIDTH = 400   # webview குறைந்தபட்ச அகலம் (px)

# ---------- App காலாவதி: இணையத்தின் தேதிப்படி இந்த ஆண்டில் மட்டுமே திறக்கும் ----------
ALLOWED_YEAR = 2026
TIME_SOURCES = (
    "https://www.google.com",
    "https://www.microsoft.com",
    "https://www.cloudflare.com",
    "https://www.apple.com",
)
IST = timezone(timedelta(hours=5, minutes=30))


def get_web_date():
    # இணைய server இன் HTTP "Date" header இலிருந்து இன்றைய தேதி (IST). கிடைக்காவிட்டால் None
    for url in TIME_SOURCES:
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=5) as resp:
                stamp = resp.headers.get("Date")
            if stamp:
                dt = parsedate_to_datetime(stamp)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(IST).date()
        except Exception:
            continue
    return None


def check_expiry():
    # True = app ஐத் தொடரலாம்; இல்லையெனில் message காட்டி False
    today = get_web_date()
    if today is None:
        QMessageBox.critical(
            None, "VAT",
            "Internet connection is required to verify the date.\n\n"
            "Please connect to the internet and open the application again.")
        return False
    if today.year != ALLOWED_YEAR:
        QMessageBox.critical(
            None, "VAT",
            f"This application is valid only for {ALLOWED_YEAR} and has expired.\n\n"
            "Please contact the developer.")
        return False
    return True


class VATWindow(QMainWindow):
    def __init__(self, names):
        super().__init__()
        self.names = names  # name.txt இல் உள்ள user பெயர்கள்
        self.setWindowTitle(APP_TITLE)
        self.resize(1280, 800)

        self.pending = None  # (user_id, password) - Go click ஆன பிறகு
        self.popup_checks = 0
        self.status_checks = 0

        self.stage = None
        self.table_checks = 0
        self.date_from = 0
        self.date_to = 0
        self.queue = []
        self.current = None
        self.token = 0
        self.download_done = False
        self.done_count = 0
        self.click_tries = 0
        self.print_tries = 0
        self.logout_tries = 0
        self.base_name = ""
        self.total_count = 0
        self.grid_row = -1
        self.csv_path = ""
        self.loop_mode = False
        self.loop_rows = []
        self.logged_in = False
        self.code_retry = 0            # "Enter Valid Security Code" retry எண்ணிக்கை
        self.login_checks = 0          # Log In க்குப் பிறகு கண்காணிப்பு எண்ணிக்கை
        self.last_status = None        # JS இன் கடைசி நிலை (waiting_code பார்த்ததா)
        self.current_work = "Challan Download"  # இந்த run இன் Work (இப்போதைய phase)
        self.combined = False          # "Challan Download + Payment Details" தேர்ந்தெடுக்கப்பட்டதா
        self.pay_base = ""             # Payment Details xlsx பெயர் (Branch Code_Branch Name)
        self.pay_headers = []          # Payment table headers
        self.pay_all = []              # தேதி வரம்புக்குள் உள்ள எல்லா rows (அனைத்து pages)
        self.pay_queue = []            # PDF download செய்ய வேண்டிய rows
        self.pay_cur = None            # இப்போது download ஆகும் row
        self.pay_si = -1               # Status column index
        self.branch_code = ""          # PDF பெயருக்கான Branch Code
        self.pdf_stem = ""             # இப்போதைய PDF பெயர் (Branch Code_Mon YYYY)
        self.stem_counts = {}          # ஒரே பெயருக்கு எத்தனை PDF வரும்
        self.pdf_path = ""             # இப்போது print ஆகும் PDF பாதை
        self.ch_all = []               # Challan list: தேதி வரம்பு rows (அனைத்து pages)
        self.ch_seen = set()           # படித்த page URL கள்
        self.err_retry = 0             # ஒரு row க்கு பிழைப் பக்கம் மீண்டும் முயன்ற முறை
        self.force_run = False         # Selected Row + Go: status எழுத்து இருந்தாலும் run செய்
        self.logout_fallback = False   # இந்தப் பக்கத்தில் Logout கிடைக்காமல் payment-list க்குப் போனதா
        self.login_modal_seen = False  # Instructions modal தெரிந்ததா
        self.instr_retry = 0           # Instructions window வராததால் reload செய்த எண்ணிக்கை
        self.last_creds = None         # reload க்காக (user_id, password)
        self.csv_watch = False   # Open CSV click ஆன பிறகு True
        self.csv_mtime = 0
        self.shram_csv_path = ""       # NEW
        self.shram_csv_watch = False   # NEW: Open CSV click ஆன பிறகு True
        self.shram_csv_mtime = 0       # NEW
        self.shram_loop_mode = False   # NEW
        self.shram_loop_rows = []      # NEW
        self.shram_grid_row = -1       # NEW
        self.shram_running = False     # NEW: ஒரு row இன் process ஓடுகிறதா
        self.shram_token = 0           # NEW: பழைய timer களைத் தவிர்க்க
        self.shram_stage = None        # NEW: prelogout / login_page / reg_page
        self.shram_pending = None      # NEW: (user id, password) - login page load ஆகும் வரை
        self.shram_creds = None        # NEW
        self.shram_retry = 0           # NEW: "... is required" retry எண்ணிக்கை
        self.shram_load_fails = 0      # NEW
        self.shram_status_checks = 0   # NEW
        self.shram_login_checks = 0    # NEW
        self.shram_last_status = None  # NEW
        self.shram_rows = []           # NEW: website table வரிசைகள்
        self.shram_todo = []           # NEW: Registration Number காலியான வரிசைகள் (way1)
        self.shram_pos = 0             # NEW
        self.shram_cur = None          # NEW
        self.shram_table_polls = 0     # NEW
        self.shram_resume = False      # NEW
        self.shram_reloaded = False    # NEW
        self.shram_downloaded = 0      # NEW
        self.shram_failed = 0          # NEW
        self.shram_skipped = 0         # NEW
        self.shram_last_err = ""       # NEW
        self.shram_dl_expected = False  # NEW
        self.shram_pdf_saved = False   # NEW
        self.shram_dir = ""            # NEW: இப்போதைய PDF folder
        self.shram_base = ""           # NEW: இப்போதைய PDF பெயர் (.pdf இல்லாமல்)
        self.shram_item_tries = 0      # NEW
        self.shram_blob_polls = 0      # NEW
        self.shram_b64_polls = 0       # NEW
        self.shram_b64_parts = []      # NEW
        self.shram_b64_total = 0       # NEW
        self.shram_b64_pos = 0         # NEW
        self.shram_regnos = []         # NEW: way2 இல் நகலெடுத்த Registration Number கள்
        self.shram_generated = False   # NEW: way2 இல் "Generate Certificate" click ஆனதா
        self.shram_gen_attempts = 0    # NEW
        self.shram_regen_polls = 0     # NEW: table மீண்டும் தயாராகக் காத்திருக்கும் எண்ணிக்கை
        self.shram_size_done = False   # NEW: rows per page = 100 அமைக்கப்பட்டதா
        self.shram_session = None      # NEW: இப்போது login ஆகியிருக்கும் (USER ID, PASSWORD); இல்லையெனில் None
        self.shram_search_retry = False  # NEW: LIN கிடைக்காவிட்டால் ஒருமுறை மீண்டும் தேடு

        self.stack = QStackedWidget()
        self.stack.setObjectName("RootCanvas")
        self.setCentralWidget(self.stack)

        self.page_login = self._build_login_page()
        self.page_vat = self._build_vat_page()
        self.page_pdf = self._build_pdf_page()

        self.stack.addWidget(self.page_login)
        self.stack.addWidget(self.page_vat)
        self.stack.addWidget(self.page_pdf)

        # Shram Suvidha page  # NEW
        self.page_shram = self._build_shram_page()  # NEW
        self.page_shram.installEventFilter(self)  # NEW
        self.stack.addWidget(self.page_shram)  # NEW
        self.stack.setCurrentWidget(self.page_login)

        # சேமித்த text size, மறைக்கும் columns, கடைசி CSV ஆகியவற்றை load செய்
        self.font_size = self.load_font_size()
        self.apply_font()
        self.apply_shram_font()  # NEW
        self.apply_hidden_columns()
        self.apply_shram_columns()
        self.load_saved_grid()
        self.load_saved_shram_grid()  # NEW

    # ------------------------------------------------------------------
    # PAGE 1: LOGIN
    # ------------------------------------------------------------------
    def _build_login_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("PageLogin")

        outer = QVBoxLayout(page)
        outer.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setObjectName("LoginCard")
        card.setFixedWidth(380)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(18)

        title = QLabel("LOGIN")
        title.setObjectName("LoginTitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # User Name
        user_label = QLabel("User Name")
        user_label.setObjectName("FieldLabel")
        self.user_combo = QComboBox()
        self.user_combo.addItem("Select...", "")
        for person in self.names:
            self.user_combo.addItem(person, person)
        self.user_combo.setCurrentIndex(0)

        user_box = QVBoxLayout()
        user_box.setSpacing(6)
        user_box.addWidget(user_label)
        user_box.addWidget(self.user_combo)
        layout.addLayout(user_box)

        # Work Type
        work_label = QLabel("Work Type")
        work_label.setObjectName("FieldLabel")
        self.work_combo = QComboBox()
        self.work_combo.addItem("Select...", "")
        self.work_combo.addItem("VAT", "VAT")
        self.work_combo.addItem("Pdf Extraction", "Pdf Extraction")
        self.work_combo.addItem("Shram Suvidha Certificate", "Shram Suvidha Certificate")  # NEW
        self.work_combo.setCurrentIndex(0)

        work_box = QVBoxLayout()
        work_box.setSpacing(6)
        work_box.addWidget(work_label)
        work_box.addWidget(self.work_combo)
        layout.addLayout(work_box)

        # Error Banner
        self.login_error = QLabel("Please select User Name and Work Type")
        self.login_error.setObjectName("LoginError")
        self.login_error.setWordWrap(True)
        self.login_error.hide()
        layout.addWidget(self.login_error)

        # Login Button
        login_btn = QPushButton("Login")
        login_btn.setObjectName("PrimaryButton")
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.clicked.connect(self._handle_login)
        layout.addWidget(login_btn)

        self.user_combo.currentIndexChanged.connect(lambda _: self.login_error.hide())
        self.work_combo.currentIndexChanged.connect(lambda _: self.login_error.hide())

        outer.addWidget(card)
        return page

    def _handle_login(self):
        user_val = self.user_combo.currentData()
        work_val = self.work_combo.currentData()

        if not user_val or not work_val:
            self.login_error.show()
            return

        self.login_error.hide()
        self.person_pill.setText(user_val)
        if work_val == "VAT":
            self.setWindowTitle(f"{APP_TITLE} - VAT")
            self.stack.setCurrentWidget(self.page_vat)
            QTimer.singleShot(0, self.fit_table_width)
        elif work_val == "Pdf Extraction":
            self.setWindowTitle(f"{APP_TITLE} - Pdf Extraction")
            self.stack.setCurrentWidget(self.page_pdf)
        elif work_val == "Shram Suvidha Certificate":  # NEW
            self.shram_person_pill.setText(user_val)  # NEW
            self.setWindowTitle(f"{APP_TITLE} - Shram Suvidha")  # NEW
            self.stack.setCurrentWidget(self.page_shram)  # NEW
            self.shram_browser.setUrl(QUrl("https://shramsuvidha.gov.in/login"))  # NEW
            QTimer.singleShot(0, self.fit_shram_table_width)  # NEW

    # ------------------------------------------------------------------
    # PAGE 2: VAT
    # ------------------------------------------------------------------
    def _build_vat_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("PageVat")
        self.vat_view_mode = "Both"      # SwapView: Table / Website / Both
        self.vat_user_sized = False      # Both இல் splitter ஐ இழுத்தால் True

        root = QVBoxLayout(page)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # TOP SECTION (div1): Slim toolbar
        toolbar = QFrame()
        toolbar.setObjectName("ToolbarPanel")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(20, 12, 20, 12)
        tb_layout.setSpacing(12)

        btn_load = QPushButton("Load")
        btn_load.setObjectName("PrimaryButton")
        btn_open_csv = QPushButton("Open CSV")
        btn_open_csv.setObjectName("SecondaryButton")
        btn_open_output = QPushButton("Open Output")
        btn_open_output.setObjectName("SecondaryButton")
        btn_single = QPushButton("Single")
        btn_single.setObjectName("SecondaryButton")
        btn_loop = QPushButton("Loop")
        btn_loop.setObjectName("SecondaryButton")

        self.vat_work_combo = QComboBox()
        self.vat_work_combo.addItem("Select Work", "")
        self.vat_work_combo.addItem("Challan Download", "Challan Download")
        self.vat_work_combo.addItem("Payment Details", "Payment Details")
        self.vat_work_combo.addItem(COMBINED_WORK, COMBINED_WORK)
        self.vat_work_combo.setCurrentIndex(0)

        btn_swap = self._make_swap_button(self.set_vat_view)

        self.person_pill = QLabel("<person name>")
        self.person_pill.setObjectName("PdfPill")
        self.person_pill.setAlignment(Qt.AlignCenter)

        pdf_pill = QLabel("<pdf file name>")
        pdf_pill.setObjectName("PdfPill")
        pdf_pill.setAlignment(Qt.AlignCenter)

        btn_plus = QPushButton("+")
        btn_plus.setObjectName("SquareIconButton")
        btn_minus = QPushButton("-")
        btn_minus.setObjectName("SquareIconButton")

        for w in (btn_load, btn_open_csv, btn_open_output, btn_single, btn_loop, btn_plus, btn_minus):
            w.setCursor(Qt.PointingHandCursor)

        tb_layout.addWidget(btn_load, stretch=1)
        tb_layout.addWidget(btn_open_csv, stretch=1)
        tb_layout.addWidget(btn_open_output, stretch=1)
        tb_layout.addWidget(btn_single, stretch=1)
        tb_layout.addWidget(btn_loop, stretch=1)
        tb_layout.addWidget(self.vat_work_combo, stretch=1)
        tb_layout.addWidget(btn_swap, stretch=1)
        tb_layout.addWidget(pdf_pill, stretch=0)
        tb_layout.addWidget(self.person_pill, stretch=0)
        tb_layout.addWidget(btn_plus, stretch=0)
        tb_layout.addWidget(btn_minus, stretch=0)

        # ---- process இணைப்பு (design மாறாது) ----
        self.btn_go = btn_single
        self.btn_loop = btn_loop
        self.lbl_csv = pdf_pill   # Load ஆன CSV பெயர் இங்கே தெரியும்
        btn_load.clicked.connect(self.on_load_excel)
        btn_open_csv.clicked.connect(self.open_csv)
        btn_open_output.clicked.connect(self.open_challans_folder)
        btn_single.clicked.connect(self.on_go_clicked)
        btn_loop.clicked.connect(self.start_loop)
        btn_plus.clicked.connect(lambda: self.change_font(FONT_STEP))
        btn_minus.clicked.connect(lambda: self.change_font(-FONT_STEP))

        root.addWidget(toolbar)

        # BOTTOM SECTION: Left table (div2) + Right Web View placeholder (div3)
        self.bottom_layout = QHBoxLayout()
        self.bottom_layout.setSpacing(16)

        # LEFT PANEL (div2)
        self.table_card = QFrame()
        self.table_card.setObjectName("TableCard")
        table_layout = QVBoxLayout(self.table_card)
        table_layout.setContentsMargins(0, 0, 0, 0)

        columns = [
            "Sn",
            "Handle Person",
            "Branch Code",
            "Branch Name",
            "TIN",
            "User ID",
            "Password",
            "Transaction Start Date",
            "Transaction End Date",
            "FY",
            "Returns Download Status",
            "Challan Download Status",
            "AO Details",
        ]

        table = QTableWidget(0, len(columns))
        table.setObjectName("VatTable")
        table.setHorizontalHeaderLabels(columns)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setHorizontalScrollMode(QTableWidget.ScrollPerPixel)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)  # தேவைப்படும்போது மட்டும்
        self.grid = table
        table.horizontalHeader().sectionResized.connect(
            lambda *_: self.fit_table_width())

        table_layout.addWidget(table)

        # table + webview இடையே இழுத்து அளவு மாற்றும் splitter
        self.vat_splitter = QSplitter(Qt.Horizontal)
        self.vat_splitter.setChildrenCollapsible(False)
        self.vat_splitter.setHandleWidth(self.bottom_layout.spacing())
        self.table_card.setMinimumWidth(200)
        self.vat_splitter.addWidget(self.table_card)
        self.vat_splitter.splitterMoved.connect(
            lambda *_: setattr(self, "vat_user_sized", True))

        # RIGHT PANEL (div3)
        self.webview_card = QFrame()
        self.webview_card.setObjectName("WebViewCard")
        self.webview_card.setMinimumWidth(WEBVIEW_MIN_WIDTH)
        wv_layout = QVBoxLayout(self.webview_card)

        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl("about:blank"))
        # Chrome print இன் default போல பின்னணி நிறங்களை அச்சிடாதே
        self.browser.settings().setAttribute(
            QWebEngineSettings.WebAttribute.PrintElementBackgrounds, False)
        self.browser.loadFinished.connect(self.on_load_finished)
        self.browser.page().pdfPrintingFinished.connect(self.on_pdf_saved)
        self.browser.page().profile().downloadRequested.connect(
            self.on_download_requested)
        wv_layout.addWidget(self.browser)

        self.vat_splitter.addWidget(self.webview_card)
        self.vat_splitter.setStretchFactor(0, 0)
        self.vat_splitter.setStretchFactor(1, 1)
        self.bottom_layout.addWidget(self.vat_splitter, stretch=1)
        root.addLayout(self.bottom_layout, stretch=1)
        return page

    # ------------------------------------------------------------------   # NEW
    # PAGE: SHRAM SUVIDHA (VAT page போலவே அதே design)
    # ------------------------------------------------------------------
    def _build_shram_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("PageVat")  # VAT page இன் அதே style பயன்படும்
        self.shram_view_mode = "Both"      # SwapView: Table / Website / Both
        self.shram_user_sized = False      # Both இல் splitter ஐ இழுத்தால் True

        root = QVBoxLayout(page)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # TOP SECTION: toolbar
        toolbar = QFrame()
        toolbar.setObjectName("ToolbarPanel")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(20, 12, 20, 12)
        tb_layout.setSpacing(12)

        btn_load = QPushButton("Load")
        btn_load.setObjectName("PrimaryButton")
        btn_open_csv = QPushButton("Open CSV")
        btn_open_csv.setObjectName("SecondaryButton")
        btn_open_output = QPushButton("Open Output")
        btn_open_output.setObjectName("SecondaryButton")
        btn_single = QPushButton("Single")
        btn_single.setObjectName("SecondaryButton")
        btn_loop = QPushButton("Loop")
        btn_loop.setObjectName("SecondaryButton")

        # Work combo: "OSH Download" மட்டும், default ஆகத் தேர்வில்
        self.shram_work_combo = QComboBox()
        self.shram_work_combo.addItem("OSH Download", "OSH Download")
        self.shram_work_combo.setCurrentIndex(0)

        btn_swap = self._make_swap_button(self.set_shram_view)

        self.shram_person_pill = QLabel("<person name>")
        self.shram_person_pill.setObjectName("PdfPill")
        self.shram_person_pill.setAlignment(Qt.AlignCenter)

        pdf_pill = QLabel("<pdf file name>")
        pdf_pill.setObjectName("PdfPill")
        pdf_pill.setAlignment(Qt.AlignCenter)

        btn_plus = QPushButton("+")
        btn_plus.setObjectName("SquareIconButton")
        btn_minus = QPushButton("-")
        btn_minus.setObjectName("SquareIconButton")

        for w in (btn_load, btn_open_csv, btn_open_output, btn_single, btn_loop, btn_plus, btn_minus):
            w.setCursor(Qt.PointingHandCursor)

        tb_layout.addWidget(btn_load, stretch=1)
        tb_layout.addWidget(btn_open_csv, stretch=1)
        tb_layout.addWidget(btn_open_output, stretch=1)
        tb_layout.addWidget(btn_single, stretch=1)
        tb_layout.addWidget(btn_loop, stretch=1)
        tb_layout.addWidget(self.shram_work_combo, stretch=1)
        tb_layout.addWidget(btn_swap, stretch=1)
        tb_layout.addWidget(pdf_pill, stretch=0)
        tb_layout.addWidget(self.shram_person_pill, stretch=0)
        tb_layout.addWidget(btn_plus, stretch=0)
        tb_layout.addWidget(btn_minus, stretch=0)

        # Load / Open CSV / Open Output / +, -  (Single, Loop பின்னர்)  # NEW
        self.shram_lbl_csv = pdf_pill
        btn_load.clicked.connect(self.on_load_shram_excel)
        btn_open_csv.clicked.connect(self.open_shram_csv)
        btn_open_output.clicked.connect(self.open_shram_output)
        self.shram_btn_go = btn_single
        self.shram_btn_loop = btn_loop
        btn_single.clicked.connect(self.shram_on_go_clicked)
        btn_loop.clicked.connect(self.shram_start_loop)
        btn_plus.clicked.connect(lambda: self.change_shram_font(FONT_STEP))
        btn_minus.clicked.connect(lambda: self.change_shram_font(-FONT_STEP))

        root.addWidget(toolbar)

        # BOTTOM SECTION: இடது table + வலது web view
        self.shram_bottom_layout = QHBoxLayout()
        self.shram_bottom_layout.setSpacing(16)

        self.shram_table_card = QFrame()
        self.shram_table_card.setObjectName("TableCard")
        table_layout = QVBoxLayout(self.shram_table_card)
        table_layout.setContentsMargins(0, 0, 0, 0)

        columns = [
            "Sn",
            "CIRCLE",
            "MODULE",
            "REGION",
            "BRANCH CODE",
            "BRANCH NAME",
            "LIN",
            "USER ID",
            "PASSWORD",
            "Acknowledgement Number",
            "Registration Number",
            "STATUS",
        ]

        table = QTableWidget(0, len(columns))
        table.setObjectName("VatTable")
        table.setHorizontalHeaderLabels(columns)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setHorizontalScrollMode(QTableWidget.ScrollPerPixel)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)  # தேவைப்படும்போது மட்டும்
        table.setColumnCount(len(SHRAM_COLUMNS))
        table.setHorizontalHeaderLabels(SHRAM_COLUMNS)
        self.shram_grid = table
        table.horizontalHeader().sectionResized.connect(
            lambda *_: self.fit_shram_table_width())

        table_layout.addWidget(table)

        # table + webview இடையே இழுத்து அளவு மாற்றும் splitter
        self.shram_splitter = QSplitter(Qt.Horizontal)
        self.shram_splitter.setChildrenCollapsible(False)
        self.shram_splitter.setHandleWidth(self.shram_bottom_layout.spacing())
        self.shram_table_card.setMinimumWidth(200)
        self.shram_splitter.addWidget(self.shram_table_card)
        self.shram_splitter.splitterMoved.connect(
            lambda *_: setattr(self, "shram_user_sized", True))

        self.shram_webview_card = QFrame()
        self.shram_webview_card.setObjectName("WebViewCard")
        self.shram_webview_card.setMinimumWidth(WEBVIEW_MIN_WIDTH)
        wv_layout = QVBoxLayout(self.shram_webview_card)

        self.shram_browser = QWebEngineView()
        self.shram_browser.setUrl(QUrl("about:blank"))
        self.shram_browser.loadFinished.connect(self.on_shram_load_finished)  # NEW
        wv_layout.addWidget(self.shram_browser)

        self.shram_splitter.addWidget(self.shram_webview_card)
        self.shram_splitter.setStretchFactor(0, 0)
        self.shram_splitter.setStretchFactor(1, 1)
        self.shram_bottom_layout.addWidget(self.shram_splitter, stretch=1)
        root.addLayout(self.shram_bottom_layout, stretch=1)
        return page

    # ---------- Shram table அகலம் = columns அகலம்; மீதி web view க்கு ----------
    def fit_shram_table_width(self, force=False):
        grid = getattr(self, "shram_grid", None)
        sp = getattr(self, "shram_splitter", None)
        if grid is None or sp is None:
            return
        if self.shram_view_mode != "Both":
            return
        need = sum(grid.columnWidth(c) for c in range(grid.columnCount())
                   if not grid.isColumnHidden(c))
        need += grid.verticalScrollBar().sizeHint().width() + 10
        avail = sp.width() if sp.width() > 100 else self.width() - 40
        avail -= sp.handleWidth()
        limit = min(int(avail * TABLE_MAX_RATIO), avail - WEBVIEW_MIN_WIDTH)
        w = max(200, min(need, limit))
        # கையால் இழுத்திருந்தால்: உள்ளடக்கத்துக்கு இடம் போதாத போது மட்டும் விரிவாக்கு (சுருக்காதே)
        if self.shram_user_sized and not force and w <= sp.sizes()[0]:
            return
        sp.setSizes([w, max(1, avail - w)])

    # ---------- SwapView (Shram): Table / Website / Both ----------
    def set_shram_view(self, mode):
        self.shram_view_mode = mode
        self.shram_user_sized = False
        self.shram_table_card.setVisible(mode in ("Table", "Both"))
        self.shram_webview_card.setVisible(mode in ("Website", "Both"))
        self.apply_shram_columns()
        if mode == "Both":
            QTimer.singleShot(0, lambda: self.fit_shram_table_width(True))

    def apply_shram_columns(self):
        # Both: BRANCH NAME, Registration Number, STATUS மட்டும்; Table / Website: எல்லா columns
        grid = getattr(self, "shram_grid", None)
        if grid is None:
            return
        show = None
        if self.shram_view_mode == "Both":
            show = {"BRANCH NAME", "Registration Number", "STATUS"}
        for c, col in enumerate(SHRAM_COLUMNS):
            visible = show is None or col in show
            grid.setColumnHidden(c, not visible)
            if visible:
                grid.resizeColumnToContents(c)
        self.fit_shram_table_width()

    # ---------- Font size: +/- எல்லா page க்கும் ஒரே அளவு ----------
    def apply_shram_font(self):
        n = self.font_size
        self.shram_grid.setStyleSheet(
            f"QTableWidget#VatTable {{ font-size: {n}px; }}"
            f"QTableWidget#VatTable QHeaderView::section {{ font-size: {n}px; }}")
        self.shram_grid.resizeRowsToContents()
        QTimer.singleShot(0, self.fit_shram_table_width)

    def change_shram_font(self, delta):
        self.change_font(delta)  # ஏற்கனவே உள்ள method: அளவு மாற்றி setting.txt இல் சேமிக்கும்
        self.apply_shram_font()

    # ---------- Window அளவு மாறும்போது Shram table அகலத்தைச் சரிசெய் ----------
    def eventFilter(self, obj, event):
        if obj is getattr(self, "page_shram", None) and event.type() == QEvent.Resize:
            self.fit_shram_table_width()
        return super().eventFilter(obj, event)

    # ------------------------------------------------------------------
    # PAGE 3: PDF EXTRACTION
    # ------------------------------------------------------------------
    def _build_pdf_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("PagePdf")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        title = QLabel("Pdf Extraction")
        title.setObjectName("PdfPageTitle")
        layout.addWidget(title)
        return page


    # ---------- Form text size: Setting\setting.txt இல் சேமி / load ----------
    def load_font_size(self):
        default = 13  # STYLESHEET இல் உள்ள table font-size (px)
        try:
            with open(SETTING_FILE, "r", encoding="utf-8") as f:
                n = int(json.load(f).get("font_size", default))
            return min(max(n, FONT_MIN), FONT_MAX)
        except (OSError, ValueError, AttributeError, TypeError):
            return default

    def save_font_size(self):
        try:
            os.makedirs(SETTING_DIR, exist_ok=True)
            with open(SETTING_FILE, "w", encoding="utf-8") as f:
                json.dump({"font_size": self.font_size}, f)
        except OSError:
            pass

    def apply_font(self):
        # table (உள்ளடக்கம் + header) க்கு மட்டும்; browser க்கு இல்லை
        n = self.font_size
        self.grid.setStyleSheet(
            f"QTableWidget#VatTable {{ font-size: {n}px; }}"
            f"QTableWidget#VatTable QHeaderView::section {{ font-size: {n}px; }}")
        self.grid.resizeRowsToContents()
        QTimer.singleShot(0, self.fit_table_width)

    # ---------- SwapView button (VAT + Shram): label எப்போதும் "SwapView" ----------
    def _make_swap_button(self, handler):
        btn = QPushButton("SwapView")
        btn.setObjectName("SecondaryButton")
        btn.setCursor(Qt.PointingHandCursor)
        menu = QMenu(btn)
        for name in ("Table", "Website", "Both"):
            act = menu.addAction(name)
            act.triggered.connect(lambda _checked=False, m=name: handler(m))
        btn.setMenu(menu)
        return btn

    # ---------- SwapView (VAT): Table / Website / Both ----------
    def set_vat_view(self, mode):
        self.vat_view_mode = mode
        self.vat_user_sized = False
        self.table_card.setVisible(mode in ("Table", "Both"))
        self.webview_card.setVisible(mode in ("Website", "Both"))
        self.apply_hidden_columns()
        if mode == "Both":
            QTimer.singleShot(0, lambda: self.fit_table_width(True))

    def apply_hidden_columns(self):
        # Both: Branch Code + 2 status columns மட்டும்; Table / Website: எல்லா columns
        grid = getattr(self, "grid", None)
        if grid is None:
            return
        show = None
        if self.vat_view_mode == "Both":
            show = {"Branch Code", "Challan Download Status", "AO Details"}
        for c, col in enumerate(EXCEL_COLUMNS):
            visible = show is None or col in show
            grid.setColumnHidden(c, not visible)
            if visible:
                grid.resizeColumnToContents(c)
        self.fit_table_width()

    # ---------- Both இல் table அகலம் = தெரியும் columns அகலம்; மீதி webview க்கு ----------
    def fit_table_width(self, force=False):
        grid = getattr(self, "grid", None)
        sp = getattr(self, "vat_splitter", None)
        if grid is None or sp is None:
            return
        if self.vat_view_mode != "Both":
            return
        need = sum(grid.columnWidth(c) for c in range(grid.columnCount())
                   if not grid.isColumnHidden(c))
        need += grid.verticalScrollBar().sizeHint().width() + 10
        avail = sp.width() if sp.width() > 100 else self.width() - 40
        avail -= sp.handleWidth()
        limit = min(int(avail * TABLE_MAX_RATIO), avail - WEBVIEW_MIN_WIDTH)
        w = max(200, min(need, limit))
        # கையால் இழுத்திருந்தால்: உள்ளடக்கத்துக்கு இடம் போதாத போது மட்டும் விரிவாக்கு (சுருக்காதே)
        if self.vat_user_sized and not force and w <= sp.sizes()[0]:
            return
        sp.setSizes([w, max(1, avail - w)])

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit_table_width()

    def change_font(self, delta):
        n = min(max(self.font_size + delta, FONT_MIN), FONT_MAX)
        if n == self.font_size:
            return
        self.font_size = n
        self.apply_font()
        self.save_font_size()

    # ---------- ChallanDownload folder ஐத் திற ----------
    def open_challans_folder(self):
        os.makedirs(VAT_OUTPUT_DIR, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(VAT_OUTPUT_DIR))

    # ---------- Loop: எல்லா rows ஐயும் வரிசையாக ----------
    def enable_go(self):
        # Loop ஓடும்போது buttons இயங்காமல் இருக்கும்
        if self.loop_mode:
            return
        self.btn_go.setEnabled(True)
        self.btn_loop.setEnabled(True)
        self.vat_work_combo.setEnabled(True)

    def fail(self, text, critical=False):
        # தனி run: message box. Loop: status cell இல் எழுதி அடுத்த row க்குப் போ
        if not self.loop_mode:
            box = QMessageBox.critical if critical else QMessageBox.warning
            box(self, "VAT", text)
            return
        self.set_status(text)
        self.save_grid()
        if self.logged_in:
            self.auto_logout()  # logout ஆன பிறகு on_logout_clicked அடுத்த row ஐத் தொடங்கும்
        else:
            QTimer.singleShot(1000, self.loop_next)

    def start_loop(self):
        if not self.work_selected():
            return
        if self.grid.rowCount() == 0:
            QMessageBox.warning(self, "VAT", "Please load an Excel / CSV file first")
            return
        self.loop_mode = True
        self.loop_rows = list(range(self.grid.rowCount()))
        self.btn_go.setEnabled(False)
        self.btn_loop.setEnabled(False)
        self.vat_work_combo.setEnabled(False)  # Loop ஓடும்போது Work மாற்ற முடியாது
        self.loop_next()

    def loop_next(self):
        if not self.loop_mode:
            return
        # "saved" status உள்ள rows ஐ message இல்லாமல் தவிர்
        row = None
        while self.loop_rows:
            r = self.loop_rows.pop(0)
            if not self.is_saved(r):
                row = r
                break
        if row is None:
            self.loop_mode = False
            self.enable_go()
            self.setWindowTitle(f"{APP_TITLE} - VAT - Loop completed")
            self.show_completed()
            return

        self.setWindowTitle(
            f"{APP_TITLE} - VAT - Loop {row + 1} / {self.grid.rowCount()}")
        self.grid.setCurrentCell(row, 0)
        self.grid.selectRow(row)
        self.grid_row = row
        self.code_retry = 0
        self.force_run = False
        self.on_go()

    # ---------- Excel மாற்றிய தேதி வடிவங்களையும் ஏற்கும் ----------
    @staticmethod
    def parse_date(text):
        parts = text.strip().split()
        if not parts:
            raise ValueError("empty date")
        s = parts[0]  # "2024-09-03 00:00:00" போன்றவற்றில் நேரத்தை நீக்கு
        for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d",
                    "%Y/%m/%d", "%d/%m/%y", "%d-%m-%y"):
            try:
                return int(datetime.strptime(s, fmt).strftime("%Y%m%d"))
            except ValueError:
                continue
        raise ValueError("bad date")

    # ---------- Status cell இல் "saved" உள்ளதா ----------
    def status_col(self):
        # Work க்கேற்ற status column: Challan Download / Payment Details
        name = ("AO Details" if self.current_work == "Payment Details"
                else "Challan Download Status")
        return EXCEL_COLUMNS.index(name)

    def phase_done(self, row, work):
        # குறிப்பிட்ட Work இன் status cell இல் "முடிந்தது" என்று உள்ளதா
        name = ("AO Details" if work == "Payment Details"
                else "Challan Download Status")
        item = self.grid.item(row, EXCEL_COLUMNS.index(name))
        if not item:
            return False
        # status cell இல் எந்த எழுத்து இருந்தாலும் "ஏற்கனவே run ஆனது"; காலி என்றால் மட்டுமே run
        return bool(item.text().strip())

    def is_saved(self, row):
        if self.combined:
            # இரண்டும் முடிந்தால் மட்டுமே தவிர்
            return (self.phase_done(row, "Challan Download")
                    and self.phase_done(row, "Payment Details"))
        return self.phase_done(row, self.current_work)

    # ---------- Selected Row button ----------
    def work_selected(self):
        work = self.vat_work_combo.currentData()
        if not work:
            QMessageBox.warning(self, "VAT", "Please select a Work first")
            return False
        if work not in ("Challan Download", "Payment Details", COMBINED_WORK):
            QMessageBox.information(
                self, "VAT", f"'{work}' is not available yet")
            return False
        self.combined = (work == COMBINED_WORK)
        self.current_work = "Challan Download" if self.combined else work
        return True

    def on_go_clicked(self):
        if not self.work_selected():
            return
        self.code_retry = 0
        self.force_run = True  # தேர்ந்தெடுத்த row: status இருந்தாலும் run செய்
        self.on_go()

    # ---------- Go click ----------
    def on_go(self):
        row = self.grid.currentRow()
        if row < 0:
            self.fail("Select Any One Row First")
            return

        if self.combined:
            # Challan இன்னும் முடியவில்லை என்றால் அதிலிருந்து; இல்லையேல் நேராக Payment Details
            self.current_work = ("Payment Details"
                                 if (not self.force_run
                                     and self.phase_done(row, "Challan Download"))
                                 else "Challan Download")

        def val(col):
            item = self.grid.item(row, EXCEL_COLUMNS.index(col))
            return item.text().strip() if item else ""

        user_id = val("User id")
        password = val("Password")
        if not (user_id and password):
            self.fail("Enter ID and Password")
            return

        code = val("Branch Code")
        name = val("Branch Name")
        fyear = val("FY")
        if not (code and name and fyear):
            self.fail("Branch Code, Branch Name and FY cannot be empty")
            return
        self.base_name = re.sub(
            r'[\\/:*?"<>|]', "_", f"{code}_{name}_FY {fyear}")
        self.pay_base = re.sub(
            r'[\\/:*?"<>|]', "_", f"{code}_{name}")
        self.branch_code = re.sub(r'[\\/:*?"<>|]', "_", code)

        from_text = val("Transaction Start Date")
        end_text = val("Transaction End Date")
        try:
            self.date_from = self.parse_date(from_text)
            self.date_to = self.parse_date(end_text)
        except ValueError:
            self.fail(
                "Enter From Date and End Date in dd/mm/yyyy format\n\n"
                f"From Date: '{from_text}'\n"
                f"End Date: '{end_text}'")
            return

        self.grid_row = self.grid.currentRow()
        self.pending = (user_id, password)
        self.instr_retry = 0
        self.btn_go.setEnabled(False)
        self.btn_loop.setEnabled(False)
        self.browser.setUrl(QUrl(LOGIN_URL))

    # ---------- page load ஆன பிறகு ----------
    def on_load_finished(self, ok):
        if self.stage == "logout_page":
            self.stage = None
            self.logout_tries = 0
            QTimer.singleShot(1500, self.click_logout)
            return

        if self.stage == "reload_list":
            self.stage = None
            QTimer.singleShot(2000, self.next_challan)
            return

        if self.stage == "payment_list":
            self.stage = None
            self.table_checks = 0
            QTimer.singleShot(1000, self.read_rows)
            return

        if self.stage == "pay_challan":
            self.stage = None
            self.print_tries = 0
            QTimer.singleShot(1500, self.check_challan_page)
            return

        if self.stage == "pay_details":
            self.stage = None
            self.table_checks = 0
            QTimer.singleShot(1000, self.read_payment_table)
            return

        if self.pending is None:
            return
        user_id, password = self.pending
        self.last_creds = (user_id, password)
        self.pending = None

        if not ok:
            self.enable_go()
            self.fail("Page failed to load", critical=True)
            return

        script = (LOGIN_JS
                  .replace("%UID%", json.dumps(user_id))
                  .replace("%PWD%", json.dumps(password)))
        self.browser.page().runJavaScript(script)

        # ஒவ்வொரு வினாடியும் நிலையைச் சரிபார் (அதிகபட்சம் 80 முறை)
        self.status_checks = 0
        self.last_status = None
        QTimer.singleShot(1000, self.check_status)

    def check_status(self):
        self.browser.page().runJavaScript("window.__vatStatus", self.on_status)

    def focus_captcha(self):
        # Qt focus ஐ browser க்குக் கொடு, பிறகு புலத்தை focus செய்
        self.browser.setFocus()
        self.browser.page().runJavaScript(FOCUS_CODE_JS)

    def on_status(self, status):
        self.status_checks += 1
        if status == "waiting_code":
            self.last_status = "waiting_code"
            self.focus_captcha()
        elif self.last_status == "waiting_code" and status in (None, ""):
            # Log In click க்குப் பிறகு பக்கம் reload ஆனது (தவறான captcha போன்றவை);
            # JS நிலை அழிந்துவிட்டது -> login முடிவை (error செய்தி) சரிபார்
            self.last_status = None
            self.login_checks = 0
            self.login_modal_seen = False
            QTimer.singleShot(500, self.check_login_result)
            return
        if status == "waiting_code" or (status in (None, "running") and self.status_checks < 80):
            QTimer.singleShot(1000, self.check_status)
            return

        if status == "done":
            self.login_checks = 0
            self.login_modal_seen = False
            QTimer.singleShot(300, self.check_login_result)
            return

        if status == "no_instructions" and self.instr_retry < 1:
            # Instructions window வரவில்லை: ஒரு முறை page ஐ reload செய்து மீண்டும் முயல்
            self.instr_retry += 1
            self.pending = self.last_creds
            self.browser.reload()
            return

        self.enable_go()
        if status == "code_timeout":
            self.fail("Security code was not entered within 30 seconds")
        elif status == "no_instructions":
            self.fail("Instructions window did not appear")
        elif status == "login_not_found":
            self.fail("Log In button not found")
        else:
            self.fail(
                "Could not click OK or fill username/password "
                f"(status: {status})")

    # ---------- Log In click க்குப் பிறகு: error / modal / success கண்காணிப்பு ----------
    def check_login_result(self):
        self.browser.page().runJavaScript(LOGIN_RESULT_JS, self.on_login_result)

    def on_login_result(self, raw):
        self.login_checks += 1
        try:
            res = json.loads(raw) if raw else {}
        except ValueError:
            res = {}

        if res.get("err"):
            self.on_login_error(res["err"])
            return

        if res.get("modal") and not self.login_modal_seen:
            # Instructions modal = login fail. செய்தி வராவிட்டால் ~2 வினாடி மட்டும் காத்திரு
            self.login_modal_seen = True
            self.login_checks = max(self.login_checks, 28)

        if res.get("ok"):
            self.logged_in = True
            self.popup_checks = 0
            QTimer.singleShot(300, self.click_marathi_ok)
            return

        if self.login_checks < 34:  # 34 x 0.3 வினாடி = சுமார் 10 வினாடி
            QTimer.singleShot(300, self.check_login_result)
            return

        if self.login_modal_seen:
            self.on_login_error("Login failed")
            return

        # 10 வினாடியில் எதுவும் வரவில்லை: பழைய நடத்தை (OK பட்டனைத் தேடு)
        self.logged_in = True
        self.popup_checks = 0
        QTimer.singleShot(300, self.click_marathi_ok)

    def on_login_error(self, msg):
        self.logged_in = False
        self.enable_go()
        if "enter valid security code" in msg.lower() and self.code_retry < 3:
            self.code_retry += 1
            self.set_status(f"{msg} (retry {self.code_retry})")
            self.save_grid()
            QTimer.singleShot(1500, self.on_go)  # அதே row ஐ மீண்டும் முயற்சி
            return
        self.set_status(msg)
        self.save_grid()
        if self.loop_mode:
            QTimer.singleShot(1000, self.loop_next)

    # ---------- Log In க்குப் பிறகு "ठीक आहे" ----------
    def click_marathi_ok(self):
        self.browser.page().runJavaScript(OK2_JS, self.on_marathi_ok)

    def on_marathi_ok(self, clicked):
        self.popup_checks += 1
        if not clicked and self.popup_checks < 30:
            QTimer.singleShot(1000, self.click_marathi_ok)
            return

        self.enable_go()
        if not clicked:
            self.fail("Post-login OK button not found")
            return

        # login ஆன பிறகு payment list பக்கத்தைத் திற
        QTimer.singleShot(1500, self.open_payment_list)

    def open_payment_list(self):
        self.ch_all = []
        self.ch_seen = set()
        if self.current_work == "Payment Details":
            # payment-list இல் நிற்காமல் assessment-order-payments பக்கத்துக்குப் போ
            self.stage = "pay_details"
            self.browser.setUrl(QUrl(PAYMENT_DETAILS_URL))
            return
        self.stage = "payment_list"
        self.browser.setUrl(QUrl(PAYMENT_LIST_URL))

    # ---------- table வரிசைகளைப் படித்து தேதி வடிகட்டு ----------
    def read_rows(self):
        self.browser.page().runJavaScript(ROWS_JS, self.on_rows)

    def on_rows(self, rows):
        if isinstance(rows, str):
            try:
                rows = json.loads(rows)
            except ValueError:
                rows = None
        if not rows:
            if self.table_checks < 30:
                self.table_checks += 1
                QTimer.singleShot(1000, self.read_rows)
            else:
                self.browser.page().runJavaScript(DIAG_JS, self.show_diag)
            return

        # பக்கம் பக்கமாகச் சேகரி: தேதி வரம்பு rows ஐ சேர்; Next இருந்தால் அடுத்த page க்குப் போ
        page_rows = rows.get("rows", []) if isinstance(rows, dict) else rows
        nxt = rows.get("next", "") if isinstance(rows, dict) else ""
        for r in page_rows:
            if self.date_from <= int(r["date"]) <= self.date_to:
                self.ch_all.append(r)
        if nxt and nxt not in self.ch_seen:
            self.ch_seen.add(nxt)
            self.table_checks = 0
            self.stage = "payment_list"
            self.browser.setUrl(QUrl(nxt))
            return

        # Challan link உள்ள rows மட்டும்; ஒரே link இரண்டு முறை வந்தால் ஒன்று மட்டும்
        seen_links = set()
        self.queue = []
        for r in self.ch_all:
            h = r.get("href", "")
            if h and h not in seen_links:
                seen_links.add(h)
                self.queue.append(r)
        self.stem_counts = {}
        for r in self.queue:
            k = self.make_stem(r["date"])
            self.stem_counts[k] = self.stem_counts.get(k, 0) + 1
        if not self.queue:
            if self.combined and self.logged_in:
                self.set_status("No rows found within the given dates")
                self.finish_challan_phase()
                return
            self.fail("No rows found within the given dates")
            return

        self.done_count = 0
        self.update_download_count()
        self.total_count = len(self.queue)
        self.next_challan()

    # ---------- Payment Details: table ஐப் படித்து xlsx ஆகச் சேமி ----------
    def read_payment_table(self):
        self.browser.page().runJavaScript(PAYMENT_TABLE_JS, self.on_payment_table)

    def on_payment_table(self, raw):
        try:
            res = json.loads(raw) if raw else {}
        except ValueError:
            res = {}

        ready = bool(res.get("found")) and bool(res.get("rows") or res.get("empty"))
        if not ready:
            if self.table_checks < 30:
                self.table_checks += 1
                QTimer.singleShot(1000, self.read_payment_table)
            else:  # table கிடைக்கவில்லை: AO Details Not Found
                self.set_status("AO Details Not Found")
                self.save_grid()
                self.auto_logout()
            return

        rows = res.get("rows") or []
        if not rows:  # "No records found."
            self.set_status("AO Details Not Found")
            self.save_grid()
            self.auto_logout()
            return

        self.collect_payment_page(res, rows)

    # ---------- Payment Details: ஒவ்வொரு page ஐயும் சேகரி ----------
    def collect_payment_page(self, res, rows):
        headers = res.get("headers") or []
        links = res.get("links") or []
        low = [h.strip().lower() for h in headers]
        if "date" not in low:
            self.fail("Date column not found in payment table")
            return
        if int(res.get("page") or 1) == 1:
            self.pay_all = []  # முதல் page இல் புதிதாகத் தொடங்கு
        self.pay_headers = headers
        di = low.index("date")
        for i, r in enumerate(rows):
            m = re.search(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})",
                          r[di] if di < len(r) else "")
            if not m:
                continue
            d = int(m.group(3) + m.group(2).zfill(2) + m.group(1).zfill(2))
            if self.date_from <= d <= self.date_to:
                self.pay_all.append({
                    "cells": list(r),
                    "href": links[i] if i < len(links) else "",
                    "ymd": d,
                    "dl": ""})

        nxt = res.get("next") or ""
        if nxt:  # அடுத்த page க்குப் போ (load ஆனதும் மீண்டும் இதே flow)
            self.table_checks = 0
            self.stage = "pay_details"
            self.browser.setUrl(QUrl(nxt))
            return
        self.start_pay_downloads()

    def start_pay_downloads(self):
        if not self.pay_all:
            self.set_status("AO Details Not Found")
            self.save_grid()
            self.auto_logout()
            return
        low = [h.strip().lower() for h in self.pay_headers]
        if "status" not in low:
            self.fail("Status column not found in payment table")
            return
        self.pay_si = low.index("status")
        self.pay_queue = []
        for it in self.pay_all:
            c = it["cells"]
            st = c[self.pay_si].strip() if self.pay_si < len(c) else ""
            if st.lower() == "success":
                it["dl"] = "Download Failed"  # PDF சேமிக்கப்பட்டால் மட்டுமே Success
                self.pay_queue.append(it)
            else:
                it["dl"] = st        # Status செய்தியை அப்படியே நகலெடு
        self.done_count = 0
        self.update_download_count()
        self.total_count = len(self.pay_queue)
        self.stem_counts = {}
        for it in self.pay_queue:
            if it["href"]:
                k = self.make_stem(it["ymd"])
                self.stem_counts[k] = self.stem_counts.get(k, 0) + 1
        self.next_pay_challan()

    def next_pay_challan(self):
        if not self.pay_queue:
            self.finish_payment()
            return
        self.pay_cur = self.pay_queue.pop(0)
        self.err_retry = 0
        self.pdf_stem = self.make_stem(self.pay_cur["ymd"])
        if not self.pay_cur["href"]:  # Challan link இல்லை: Failed ஆகவே இருக்கட்டும்
            QTimer.singleShot(0, self.next_pay_challan)
            return
        self.download_done = False
        self.print_tries = 0
        self.stage = "pay_challan"
        self.browser.setUrl(QUrl(self.pay_cur["href"]))

    def finish_payment(self):
        headers = list(self.pay_headers) + ["DownloadStatus"]
        rows = []
        for it in self.pay_all:
            cells = list(it["cells"])
            cells += [""] * (len(self.pay_headers) - len(cells))
            rows.append(cells + [it["dl"]])
        try:
            self.save_payment_xlsx(headers, rows)
        except ImportError:
            self.fail("openpyxl is not installed (pip install openpyxl)")
            return
        except Exception as e:
            self.fail(f"Could not save the payment xlsx: {e}")
            return

        if self.done_count > 0:
            self.set_status(f"{self.done_count} AO PDF(s) saved")
        else:
            self.set_status("No AO PDF downloaded")
        self.save_grid()
        self.auto_logout()

    def payment_xlsx_name(self):
        # Challan PDF போலவே: இருப்பதில் மிகப்பெரிய எண் + 1 (replace இல்லை)
        pat = re.compile(
            r"^" + re.escape(self.pay_base) + r"(?:_(\d+))?\.xlsx$", re.I)
        nums = []
        try:
            for f in os.listdir(PAYMENT_DIR):
                m = pat.match(f)
                if m:
                    nums.append(int(m.group(1)) if m.group(1) else 0)
        except OSError:
            pass
        if not nums:
            return f"{self.pay_base}.xlsx"
        return f"{self.pay_base}_{max(nums) + 1}.xlsx"

    @staticmethod
    def payment_cell(header, v):
        # Sl No. மற்றும் Amount மட்டும் எண்ணாக; மற்றவை (TIN, GRN, CIN...) text ஆகவே
        if header.strip().lower() in ("sl no.", "amount"):
            s = v.replace(",", "").strip()
            if re.fullmatch(r"-?\d+", s):
                return int(s)
            if re.fullmatch(r"-?\d+\.\d+", s):
                return float(s)
        return v

    def save_payment_xlsx(self, headers, rows):
        from openpyxl import Workbook
        from openpyxl.styles import Font

        # "Action" column (பட்டன் மட்டும்) சேர்க்கப்படாது
        keep = [i for i, h in enumerate(headers) if h.strip().lower() != "action"]
        os.makedirs(PAYMENT_DIR, exist_ok=True)
        path = os.path.join(PAYMENT_DIR, self.payment_xlsx_name())

        wb = Workbook()
        ws = wb.active
        ws.title = "Payment Details"
        ws.append([headers[i] for i in keep])
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in rows:
            ws.append([
                self.payment_cell(headers[i], r[i] if i < len(r) else "")
                for i in keep])
        for col in ws.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(width + 2, 8), 40)
        wb.save(path)
        wb.close()
        return path

    # ---------- ஒவ்வொரு Challan ஆக click செய் ----------
    # ---------- எல்லாம் முடிந்த பிறகு தானாக Logout ----------
    def auto_logout(self):
        self.save_grid()  # ஒவ்வொரு logout இன்போதும் datagrid சேமிக்கப்படும்
        self.logout_fallback = False
        # Logout க்கு முன் அந்தந்த work இன் list பக்கத்தைத் திற; load ஆனதும் Logout click செய்
        self.stage = "logout_page"
        if self.current_work == "Payment Details":
            self.browser.setUrl(QUrl(PAYMENT_DETAILS_URL))
        else:
            self.browser.setUrl(QUrl(PAYMENT_LIST_URL))

    def show_completed(self):
        QMessageBox.information(self, "VAT", "Completed")

    def click_logout(self):
        self.browser.page().runJavaScript(LOGOUT_CLICK_JS, self.on_logout_clicked)

    def on_logout_clicked(self, clicked):
        if clicked:
            self.logged_in = False
            if self.loop_mode:
                # Logout பக்கம் load ஆக நேரம் கொடுத்து, அடுத்த row க்குப் போ
                QTimer.singleShot(3000, self.loop_next)
            else:
                QTimer.singleShot(1000, self.show_completed)
            return
        self.logout_tries += 1
        if self.logout_tries < 8:
            QTimer.singleShot(1000, self.click_logout)
        elif self.current_work == "Payment Details" and not self.logout_fallback:
            # இந்தப் பக்கத்தில் கிடைக்கவில்லை: ஒருமுறை payment-list பக்கம் வழியாக முயல்
            self.logout_fallback = True
            self.stage = "logout_page"
            self.browser.setUrl(QUrl(PAYMENT_LIST_URL))
        else:
            was_loop = self.loop_mode
            self.loop_mode = False
            self.enable_go()
            QMessageBox.warning(
                self, "VAT",
                "Logout button not found"
                + ("\nLoop stopped" if was_loop else ""))

    def finish_challan_phase(self):
        # Combined: Challan முடிந்ததும் logout செய்யாமல் Payment Details க்குப் போ
        if self.combined and self.current_work == "Challan Download":
            self.save_grid()
            row = self.grid.currentRow()
            if (not self.force_run and row >= 0
                    and self.phase_done(row, "Payment Details")):
                self.auto_logout()  # AO cell ஏற்கனவே நிரம்பியுள்ளது: AO ஐத் தவிர்
                return
            self.current_work = "Payment Details"
            self.logout_fallback = False
            self.stage = "pay_details"
            self.browser.setUrl(QUrl(PAYMENT_DETAILS_URL))
            return
        self.auto_logout()

    def next_challan(self):
        if not self.queue:
            if self.done_count > 0:
                self.set_status(f"{self.done_count} challan PDF(s) saved")
            else:
                self.set_status("No challan PDF downloaded")
            self.finish_challan_phase()
            return

        self.current = self.queue.pop(0)
        self.download_done = False
        self.pdf_stem = self.make_stem(self.current["date"])
        self.print_tries = 0
        self.err_retry = 0
        # button click க்குப் பதிலாக Challan link ஐ நேராகத் திற (list reload தேவையில்லை)
        self.stage = "pay_challan"
        self.browser.setUrl(QUrl(self.current["href"]))

    def click_challan(self):
        script = CHALLAN_JS.replace("%ROW%", str(int(self.current["row"])))
        self.browser.page().runJavaScript(script, self.on_challan_clicked)

    def on_challan_clicked(self, clicked):
        if not clicked:
            if self.click_tries < 10:
                self.click_tries += 1
                QTimer.singleShot(1000, self.click_challan)
            else:
                self.next_challan()  # இந்த row ஐத் தவிர்
            return

        self.print_tries = 0
        QTimer.singleShot(1500, self.check_challan_page)

    # ---------- Challan பக்கத்தை நேரடியாக PDF ஆகச் சேமி ----------
    def check_challan_page(self):
        self.browser.page().runJavaScript(
            "!!document.querySelector('table.challan')",
            self.on_challan_page)

    def on_challan_page(self, found):
        if not found:
            # challan இல்லை: "Something Went Wrong" பிழைப் பக்கமா என்று பார்
            self.browser.page().runJavaScript(ERROR_PAGE_JS, self.on_challan_missing)
            return

        self.browser.page().runJavaScript(CHALLAN_TEXT_JS, self.on_challan_text)

    def on_challan_missing(self, is_err):
        if is_err:
            if self.err_retry < 1:  # "try again in a few moments": ஒரு முறை மீண்டும் முயல்
                self.err_retry += 1
                self.print_tries = 0
                QTimer.singleShot(3000, self.reopen_challan)
                return
            # மீண்டும் வந்தால்: AO இல் xlsx DownloadStatus இல் எழுது; அடுத்த row க்குப் போ
            if self.current_work == "Payment Details" and self.pay_cur:
                self.pay_cur["dl"] = "Something Went Wrong"
            self.go_back_to_list()
            return
        self.print_tries += 1
        if self.print_tries < 15:
            QTimer.singleShot(1000, self.check_challan_page)
        else:
            self.go_back_to_list()

    def reopen_challan(self):
        item = self.pay_cur if self.current_work == "Payment Details" else self.current
        if not item or not item.get("href"):
            self.go_back_to_list()
            return
        self.stage = "pay_challan"
        self.browser.setUrl(QUrl(item["href"]))

    def on_challan_text(self, txt):
        # print க்கு முன் சரிபார்: challan பகுதி உள்ளதா, (Challan Download இல்) சரியான URN தானா
        expected = ""
        if self.current_work == "Challan Download" and self.current:
            expected = re.sub(r"\s+", "", str(self.current.get("urn", ""))).upper()
        got = re.sub(r"\s+", "", txt or "").upper()
        if not got or (expected and expected not in got):
            self.print_tries += 1
            if self.print_tries < 15:
                QTimer.singleShot(1000, self.check_challan_page)
            else:
                self.go_back_to_list()  # இந்த row Failed; வேறு page ஐ print செய்யாதே
            return
        self.browser.page().runJavaScript(ISOLATE_JS, self.on_isolated)

    def on_isolated(self, ok):
        if not ok:  # challan பகுதி இல்லை: முழு page ஐ print செய்யாதே
            self.go_back_to_list()
            return
        # logo படம் ஏற்ற சிறிது நேரம் கொடு
        QTimer.singleShot(1500, self.save_challan_pdf)

    # ---------- Excel / CSV data சரிபார்ப்பு ----------
    def validate_data(self, data, nums):
        # data: EXCEL_COLUMNS வரிசையில் row பட்டியல்; nums: ஒவ்வொன்றின் Excel row எண்
        errs = []
        col = {c: i for i, c in enumerate(EXCEL_COLUMNS)}
        required = ["Branch Code", "Branch Name", "User id", "Password",
                    "Transaction Start Date", "Transaction End Date", "FY"]
        start_c, end_c = "Transaction Start Date", "Transaction End Date"
        seen = {}  # User id (பெரிய எழுத்தில்) -> முதலில் வந்த row

        for vals, n in zip(data, nums):
            def v(c):
                return vals[col[c]].strip()

            # காலி cell
            for c in required:
                if not v(c):
                    errs.append(f"Row {n} - {c}: is empty")

            # Branch Code: எண்கள் மட்டும்
            code = v("Branch Code")
            if code and not re.fullmatch(r"[0-9]+", code):
                errs.append(f'Row {n} - Branch Code: "{code}" must be numbers only')

            # தேதிகள்
            ints = {}
            for c in (start_c, end_c):
                s = v(c)
                if not s:
                    continue
                try:
                    ints[c] = self.parse_date(s)
                except ValueError:
                    errs.append(f'Row {n} - {c}: "{s}" is not a valid date')
            if len(ints) == 2 and ints[end_c] < ints[start_c]:
                errs.append(
                    f'Row {n} - {end_c}: "{v(end_c)}" is before {start_c} "{v(start_c)}"')

            # FY: 2026-27 வடிவம்; இரண்டாம் பகுதி = அடுத்த ஆண்டின் கடைசி 2 இலக்கம்
            fy = v("FY")
            if fy:
                m = re.fullmatch(r"([0-9]{4})-([0-9]{2})", fy)
                if not m:
                    errs.append(f'Row {n} - FY: "{fy}" must be like 2026-27')
                else:
                    nxt = (int(m.group(1)) + 1) % 100
                    if int(m.group(2)) != nxt:
                        errs.append(
                            f'Row {n} - FY: "{fy}" is wrong, it should be '
                            f'{m.group(1)}-{nxt:02d}')

            # User id duplicate
            uid = v("User id")
            if uid:
                k = uid.upper()
                if k in seen:
                    errs.append(
                        f'Row {n} - User id: "{uid}" is duplicate (same as row {seen[k]})')
                else:
                    seen[k] = n
        return errs

    def show_validation_errors(self, errs, head, title="VAT"):
        msg = head + "\n\n" + "\n".join(errs[:20])
        if len(errs) > 20:
            msg += f"\n... and {len(errs) - 20} more error(s)"
        QMessageBox.critical(self, title, msg)

    # ---------- Excel Load ----------
    @staticmethod
    def cell_text(v):
        if v is None:
            return ""
        if isinstance(v, date):  # datetime உம் இதில் அடங்கும்
            return v.strftime("%d/%m/%Y")
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return str(v).strip()

    def on_load_excel(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select an Excel / CSV file", "", "Excel / CSV (*.xlsx *.csv)")
        if not path:
            return

        if path.lower().endswith(".csv"):
            rows = None
            for enc in ("utf-8-sig", "cp1252"):
                try:
                    with open(path, "r", encoding=enc, newline="") as f:
                        rows = [tuple(r) for r in csv.reader(f)]
                    break
                except UnicodeDecodeError:
                    continue
                except OSError as e:
                    QMessageBox.critical(
                        self, "VAT", f"Could not read the CSV file:\n{e}")
                    return
            if rows is None:
                QMessageBox.critical(
                    self, "VAT", "Could not determine the encoding of the CSV file")
                return
        else:
            try:
                from openpyxl import load_workbook
            except ImportError:
                QMessageBox.critical(
                    self, "VAT",
                    "openpyxl is not installed.\n\npip install openpyxl")
                return

            try:
                wb = load_workbook(path, data_only=True)
                rows = list(wb.active.iter_rows(values_only=True))
                wb.close()
            except Exception as e:
                QMessageBox.critical(
                    self, "VAT", f"Could not read the Excel file:\n{e}")
                return

        if not rows:
            QMessageBox.critical(self, "VAT", "The active sheet is empty")
            return

        # header: முன்/பின் இடைவெளி, பெரிய/சிறிய எழுத்து வேறுபாடு பொருட்டல்ல
        found = []  # (column index, பெயர்)
        for i, h in enumerate(rows[0]):
            name = " ".join(str(h).split()) if h is not None else ""
            if name:
                found.append((i, name))

        canon = {c.lower(): c for c in EXCEL_COLUMNS}
        names = [n.lower() for _, n in found]
        missing = [c for c in EXCEL_COLUMNS if c.lower() not in names]
        extra = [n for _, n in found if n.lower() not in canon]
        dup = sorted({n for n in names if names.count(n) > 1})
        if missing or extra or dup:
            msg = "The columns in the active sheet are incorrect.\n"
            if missing:
                msg += "\nMissing: " + ", ".join(missing)
            if extra:
                msg += "\nExtra: " + ", ".join(extra)
            if dup:
                msg += "\nDuplicate: " + ", ".join(dup)
            QMessageBox.critical(self, "VAT", msg)
            return

        idx = {canon[n.lower()]: i for i, n in found}
        data = []
        nums = []  # ஒவ்வொரு data row இன் Excel row எண் (header = 1)
        for n, r in enumerate(rows[1:], start=2):
            vals = [self.cell_text(r[idx[c]] if idx[c] < len(r) else None)
                    for c in EXCEL_COLUMNS]
            if any(vals):  # முழுக்க காலியான row ஐத் தவிர்
                data.append(vals)
                nums.append(n)

        if not data:
            QMessageBox.warning(self, "VAT", "The sheet has no data rows")
            return

        errs = self.validate_data(data, nums)
        if errs:
            self.show_validation_errors(
                errs, "The file has errors. Nothing was loaded.")
            return

        # Excel -> Setting\<அதே பெயர்>.csv
        base = os.path.splitext(os.path.basename(path))[0]
        csv_path = os.path.join(INPUT_DIR, base + ".csv")
        same_file = os.path.abspath(path) == os.path.abspath(csv_path)
        if os.path.exists(csv_path) and not same_file:
            ans = QMessageBox.question(
                self, "VAT",
                f"'{base}.csv' already exists.\n"
                "Overwrite? (previously saved status counts will be lost)",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if ans != QMessageBox.Yes:
                return
        try:
            self.write_csv(csv_path, data)
            data = self.read_csv(csv_path)  # grid இல் CSV இலிருந்தே load
        except (OSError, ValueError) as e:
            QMessageBox.critical(
                self, "VAT", f"Could not save/read the CSV:\n{e}")
            return

        self.csv_path = csv_path
        self.lbl_csv.setText("Loaded File Name : " + os.path.basename(csv_path))
        self.fill_grid(data)
        self.remember_csv()

    def set_status(self, text):
        # தேர்ந்தெடுத்த row இல், Work க்கேற்ற status cell இல் எழுது
        row = self.grid_row
        if row < 0 or row >= self.grid.rowCount():
            return
        col = self.status_col()
        self.grid.setItem(row, col, QTableWidgetItem(text))
        self.grid.resizeColumnToContents(col)

    def update_download_count(self):
        # PDF வந்தவுடன் எண்ணிக்கை
        self.set_status(str(self.done_count))

    def fill_grid(self, data):
        self.grid.clearSelection()
        self.grid.setRowCount(len(data))
        for r, vals in enumerate(data):
            for c, v in enumerate(vals):
                self.grid.setItem(r, c, QTableWidgetItem(v))
        self.apply_hidden_columns()
        self.grid.resizeColumnsToContents()
        self.grid_row = -1

    # ---------- CSV சேமிப்பு / தானியங்கி load ----------
    @staticmethod
    def write_csv(path, rows, columns=None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(columns or EXCEL_COLUMNS)
            w.writerows(rows)

    @staticmethod
    def read_csv(path, nums_out=None, columns=None):
        cols = columns or EXCEL_COLUMNS
        # Excel save செய்த CSV (ANSI / ; delimiter / extra காலி columns) உம் படிக்கும்
        text = None
        for enc in ("utf-8-sig", "cp1252"):
            try:
                with open(path, "r", encoding=enc, newline="") as f:
                    text = f.read()
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            raise ValueError("Could not determine the encoding of the CSV file")

        first = text.split("\n", 1)[0]
        delim = max(",;\t", key=first.count)
        rd = list(csv.reader(io.StringIO(text, newline=""), delimiter=delim))
        if not rd:
            raise ValueError("The CSV is empty")

        # header: இடைவெளி / பெரிய-சிறிய எழுத்து / வரிசை பொருட்டல்ல; காலி header புறக்கணிக்கப்படும்
        found = []
        for i, h in enumerate(rd[0]):
            name = " ".join(h.split())
            if name:
                found.append((i, name))
        canon = {c.lower(): c for c in cols}
        names = [n.lower() for _, n in found]
        missing = [c for c in cols if c.lower() not in names]
        extra = [n for _, n in found if n.lower() not in canon]
        dup = sorted({n for n in names if names.count(n) > 1})
        if missing or extra or dup:
            msg = "The CSV columns are incorrect."
            if missing:
                msg += "\nMissing: " + ", ".join(missing)
            if extra:
                msg += "\nExtra: " + ", ".join(extra)
            if dup:
                msg += "\nDuplicate: " + ", ".join(dup)
            raise ValueError(msg)

        idx = {canon[n.lower()]: i for i, n in found}
        out = []
        for n, r in enumerate(rd[1:], start=2):
            vals = [(r[idx[c]].strip() if idx[c] < len(r) else "")
                    for c in cols]
            if any(vals):
                out.append(vals)
                if nums_out is not None:
                    nums_out.append(n)
        return out

    def remember_csv(self):
        # கடைசியாகப் பயன்படுத்திய CSV இன் பெயரை மட்டும் நினைவில் வை
        try:
            os.makedirs(SETTING_DIR, exist_ok=True)
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump({"csv": os.path.basename(self.csv_path)},
                          f, ensure_ascii=False)
        except OSError:
            pass

    def save_grid(self):
        # Grid இன் தற்போதைய நிலையை (status உட்பட) load ஆன CSV இலேயே எழுது
        if not self.csv_path or self.grid.rowCount() == 0:
            return
        rows = []
        for r in range(self.grid.rowCount()):
            vals = []
            for c in range(len(EXCEL_COLUMNS)):
                item = self.grid.item(r, c)
                vals.append(item.text() if item else "")
            rows.append(vals)
        try:
            self.write_csv(self.csv_path, rows)
            self.csv_mtime = self.file_mtime()
        except OSError:
            pass  # CSV வேறு நிரலில் (எ.கா. Excel) திறந்திருந்தால் எழுத முடியாது

    # ---------- Open CSV: active CSV ஐ திற; edit செய்து மூடியதும் grid refresh ----------
    def file_mtime(self):
        try:
            return os.path.getmtime(self.csv_path)
        except OSError:
            return 0

    def open_csv(self):
        if self.loop_mode:
            QMessageBox.warning(self, "VAT", "Please wait until the loop completes")
            return
        if not self.csv_path or not os.path.isfile(self.csv_path):
            QMessageBox.warning(self, "VAT", "Please load an Excel / CSV file first")
            return
        self.save_grid()  # சமீபத்திய status CSV இல் இருக்கட்டும்
        self.csv_mtime = self.file_mtime()
        self.csv_watch = True
        QDesktopServices.openUrl(QUrl.fromLocalFile(self.csv_path))

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.ActivationChange and self.isActiveWindow():
            QTimer.singleShot(300, self.reload_edited_csv)
            QTimer.singleShot(300, self.reload_edited_shram_csv)  # NEW

    def reload_edited_csv(self):
        if not self.csv_watch or self.loop_mode:
            return
        m = self.file_mtime()
        if m == self.csv_mtime:
            return
        nums = []
        try:
            data = self.read_csv(self.csv_path, nums)
        except OSError:
            return  # இன்னும் lock இல் - அடுத்த முறை முயற்சி
        except ValueError as e:
            self.csv_mtime = m
            QMessageBox.critical(
                self, "VAT", f"Could not reload the edited CSV:\n{e}")
            return
        self.csv_mtime = m
        errs = self.validate_data(data, nums)
        if errs:
            self.show_validation_errors(
                errs, "The edited CSV has errors. The grid was not refreshed.")
            return
        self.fill_grid(data)

    def load_saved_grid(self):
        if not os.path.isfile(DATA_FILE):
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                obj = json.load(f)
            name = obj.get("csv", "")
            if not name:
                return
            path = os.path.join(INPUT_DIR, os.path.basename(name))
            if not os.path.isfile(path):
                return
            data = self.read_csv(path)
        except (OSError, ValueError, AttributeError, TypeError):
            return
        self.csv_path = path
        self.lbl_csv.setText("Loaded File Name : " + os.path.basename(path))
        self.fill_grid(data)

    # ==================================================================
    # SHRAM SUVIDHA: Load / Open CSV / Open Output  # NEW
    # ==================================================================
    def open_shram_output(self):
        os.makedirs(SHRAM_OUTPUT_DIR, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(SHRAM_OUTPUT_DIR))

    def validate_shram_data(self, data, nums):
        # data: SHRAM_COLUMNS வரிசையில் row பட்டியல்; nums: ஒவ்வொன்றின் Excel row எண்
        errs = []
        col = {c: i for i, c in enumerate(SHRAM_COLUMNS)}
        required = ["BRANCH CODE", "BRANCH NAME", "LIN", "USER ID", "PASSWORD"]

        for vals, n in zip(data, nums):
            def v(c):
                return vals[col[c]].strip()

            # காலி cell
            for c in required:
                if not v(c):
                    errs.append(f"Row {n} - {c}: is empty")

            # BRANCH CODE: எண்கள் மட்டும்
            code = v("BRANCH CODE")
            if code and not re.fullmatch(r"[0-9]+", code):
                errs.append(f'Row {n} - BRANCH CODE: "{code}" must be numbers only')

            # LIN: 3-7325-6528-7 வடிவம்; எண்கள் மற்றும் - மட்டும்
            lin = v("LIN")
            if lin:
                if not re.fullmatch(r"[0-9\-]+", lin):
                    errs.append(
                        f'Row {n} - LIN: "{lin}" must contain only numbers and "-"')
                elif not LIN_PATTERN.fullmatch(lin):
                    errs.append(
                        f'Row {n} - LIN: "{lin}" must be in the format 3-7325-6528-7')

            # USER ID / PASSWORD: duplicate அனுமதி - சரிபார்ப்பு இல்லை
        return errs

    def on_load_shram_excel(self):
        title = "Shram Suvidha"
        path, _ = QFileDialog.getOpenFileName(
            self, "Select an Excel / CSV file", "", "Excel / CSV (*.xlsx *.csv)")
        if not path:
            return

        if path.lower().endswith(".csv"):
            rows = None
            for enc in ("utf-8-sig", "cp1252"):
                try:
                    with open(path, "r", encoding=enc, newline="") as f:
                        text = f.read()
                    first = text.split("\n", 1)[0]
                    delim = max(",;\t", key=first.count)
                    rows = [tuple(r) for r in csv.reader(
                        io.StringIO(text, newline=""), delimiter=delim)]
                    break
                except UnicodeDecodeError:
                    continue
                except OSError as e:
                    QMessageBox.critical(
                        self, title, f"Could not read the CSV file:\n{e}")
                    return
            if rows is None:
                QMessageBox.critical(
                    self, title, "Could not determine the encoding of the CSV file")
                return
        else:
            try:
                from openpyxl import load_workbook
            except ImportError:
                QMessageBox.critical(
                    self, title,
                    "openpyxl is not installed.\n\npip install openpyxl")
                return
            try:
                wb = load_workbook(path, data_only=True)
                rows = list(wb.active.iter_rows(values_only=True))
                wb.close()
            except Exception as e:
                QMessageBox.critical(
                    self, title, f"Could not read the Excel file:\n{e}")
                return

        if not rows:
            QMessageBox.critical(self, title, "The active sheet is empty")
            return

        # header: முன்/பின் இடைவெளி, பெரிய/சிறிய எழுத்து வேறுபாடு பொருட்டல்ல
        found = []
        for i, h in enumerate(rows[0]):
            name = " ".join(str(h).split()) if h is not None else ""
            if name:
                found.append((i, name))

        canon = {c.lower(): c for c in SHRAM_COLUMNS}
        names = [n.lower() for _, n in found]
        missing = [c for c in SHRAM_COLUMNS if c.lower() not in names]
        extra = [n for _, n in found if n.lower() not in canon]
        dup = sorted({n for n in names if names.count(n) > 1})
        if missing or extra or dup:
            msg = "The columns in the active sheet are incorrect.\n"
            if missing:
                msg += "\nMissing: " + ", ".join(missing)
            if extra:
                msg += "\nExtra: " + ", ".join(extra)
            if dup:
                msg += "\nDuplicate: " + ", ".join(dup)
            QMessageBox.critical(self, title, msg)
            return

        idx = {canon[n.lower()]: i for i, n in found}
        data = []
        nums = []  # ஒவ்வொரு data row இன் Excel row எண் (header = 1)
        for n, r in enumerate(rows[1:], start=2):
            vals = [self.cell_text(r[idx[c]] if idx[c] < len(r) else None)
                    for c in SHRAM_COLUMNS]
            if any(vals):  # முழுக்க காலியான row ஐத் தவிர்
                data.append(vals)
                nums.append(n)

        if not data:
            QMessageBox.warning(self, title, "The sheet has no data rows")
            return

        errs = self.validate_shram_data(data, nums)
        if errs:
            self.show_validation_errors(
                errs, "The file has errors. Nothing was loaded.", title)
            return

        # Excel -> ShramSuvidha\Input\<அதே பெயர்>.csv
        base = os.path.splitext(os.path.basename(path))[0]
        csv_path = os.path.join(SHRAM_INPUT_DIR, base + ".csv")
        same_file = os.path.abspath(path) == os.path.abspath(csv_path)
        if os.path.exists(csv_path) and not same_file:
            ans = QMessageBox.question(
                self, title,
                f"'{base}.csv' already exists.\n"
                "Overwrite? (previously saved status will be lost)",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if ans != QMessageBox.Yes:
                return
        try:
            self.write_csv(csv_path, data, SHRAM_COLUMNS)
            data = self.read_csv(csv_path, columns=SHRAM_COLUMNS)
        except (OSError, ValueError) as e:
            QMessageBox.critical(
                self, title, f"Could not save/read the CSV:\n{e}")
            return

        self.shram_csv_path = csv_path
        self.shram_lbl_csv.setText("Loaded File Name : " + os.path.basename(csv_path))
        self.fill_shram_grid(data)
        self.remember_shram_csv()

    def fill_shram_grid(self, data):
        self.shram_grid.clearSelection()
        self.shram_grid.setRowCount(len(data))
        for r, vals in enumerate(data):
            for c, v in enumerate(vals):
                self.shram_grid.setItem(r, c, QTableWidgetItem(v))
        self.shram_grid.resizeColumnsToContents()
        self.shram_grid.resizeRowsToContents()
        self.fit_shram_table_width()

    def remember_shram_csv(self):
        try:
            os.makedirs(SHRAM_SETTING_DIR, exist_ok=True)
            with open(SHRAM_DATA_FILE, "w", encoding="utf-8") as f:
                json.dump({"csv": os.path.basename(self.shram_csv_path)},
                          f, ensure_ascii=False)
        except OSError:
            pass

    def save_shram_grid(self):
        # Grid இன் தற்போதைய நிலையை (STATUS உட்பட) load ஆன CSV இலேயே எழுது
        if not self.shram_csv_path or self.shram_grid.rowCount() == 0:
            return
        rows = []
        for r in range(self.shram_grid.rowCount()):
            vals = []
            for c in range(len(SHRAM_COLUMNS)):
                item = self.shram_grid.item(r, c)
                vals.append(item.text() if item else "")
            rows.append(vals)
        try:
            self.write_csv(self.shram_csv_path, rows, SHRAM_COLUMNS)
            self.shram_csv_mtime = self.shram_file_mtime()
        except OSError:
            pass  # CSV Excel இல் திறந்திருந்தால் எழுத முடியாது

    def shram_file_mtime(self):
        try:
            return os.path.getmtime(self.shram_csv_path)
        except OSError:
            return 0

    def open_shram_csv(self):
        if self.shram_loop_mode:
            QMessageBox.warning(self, "Shram Suvidha", "Please wait until the loop completes")
            return
        if not self.shram_csv_path or not os.path.isfile(self.shram_csv_path):
            QMessageBox.warning(
                self, "Shram Suvidha", "Please load an Excel / CSV file first")
            return
        self.save_shram_grid()  # சமீபத்திய STATUS CSV இல் இருக்கட்டும்
        self.shram_csv_mtime = self.shram_file_mtime()
        self.shram_csv_watch = True
        QDesktopServices.openUrl(QUrl.fromLocalFile(self.shram_csv_path))

    def reload_edited_shram_csv(self):
        if not self.shram_csv_watch or self.shram_loop_mode:
            return
        m = self.shram_file_mtime()
        if m == self.shram_csv_mtime:
            return
        nums = []
        try:
            data = self.read_csv(self.shram_csv_path, nums, SHRAM_COLUMNS)
        except OSError:
            return  # இன்னும் lock இல் - அடுத்த முறை முயற்சி
        except ValueError as e:
            self.shram_csv_mtime = m
            QMessageBox.critical(
                self, "Shram Suvidha", f"Could not reload the edited CSV:\n{e}")
            return
        self.shram_csv_mtime = m
        errs = self.validate_shram_data(data, nums)
        if errs:
            self.show_validation_errors(
                errs, "The edited CSV has errors. The grid was not refreshed.",
                "Shram Suvidha")
            return
        self.fill_shram_grid(data)

    def load_saved_shram_grid(self):
        if not os.path.isfile(SHRAM_DATA_FILE):
            return
        try:
            with open(SHRAM_DATA_FILE, "r", encoding="utf-8") as f:
                obj = json.load(f)
            name = obj.get("csv", "")
            if not name:
                return
            path = os.path.join(SHRAM_INPUT_DIR, os.path.basename(name))
            if not os.path.isfile(path):
                return
            data = self.read_csv(path, columns=SHRAM_COLUMNS)
        except (OSError, ValueError, AttributeError, TypeError):
            return
        self.shram_csv_path = path
        self.shram_lbl_csv.setText("Loaded File Name : " + os.path.basename(path))
        self.fill_shram_grid(data)

    # ==================================================================
    # SHRAM SUVIDHA: Single / Loop process  # NEW
    # ==================================================================
    def shram_set_status(self, text):
        row = self.shram_grid_row
        if row < 0 or row >= self.shram_grid.rowCount():
            return
        col = SHRAM_COLUMNS.index("STATUS")
        self.shram_grid.setItem(row, col, QTableWidgetItem(text))
        self.shram_grid.resizeColumnToContents(col)
        self.fit_shram_table_width()

    def shram_enable_go(self):
        # Loop ஓடும்போது buttons இயங்காமல் இருக்கும்
        if self.shram_loop_mode:
            return
        self.shram_btn_go.setEnabled(True)
        self.shram_btn_loop.setEnabled(True)
        self.shram_work_combo.setEnabled(True)

    def shram_is_done(self, row):
        # இறுதிப் படி முடிந்தபின் STATUS "Done ..." என்று எழுதப்படும் (பின்னர் சேர்க்கப்படும்)
        item = self.shram_grid.item(row, SHRAM_COLUMNS.index("STATUS"))
        return bool(item and re.match(r"\s*Done\b", item.text(), re.I))

    def shram_fail(self, text, critical=False):
        # தனி run: message box. Loop: STATUS cell இல் எழுதி அடுத்த row க்குப் போ
        self.shram_running = False
        self.shram_session = None
        if not self.shram_loop_mode:
            self.shram_enable_go()
            box = QMessageBox.critical if critical else QMessageBox.warning
            box(self, "Shram Suvidha", text)
            return
        self.shram_set_status(text)
        self.save_shram_grid()
        self.shram_export_region_xlsx()
        QTimer.singleShot(1000, self.shram_loop_next)

    # ---------- Single ----------
    def shram_on_go_clicked(self):
        if self.shram_grid.rowCount() == 0:
            QMessageBox.warning(
                self, "Shram Suvidha", "Please load an Excel / CSV file first")
            return
        row = self.shram_grid.currentRow()
        if row >= 0 and self.shram_is_done(row):
            QMessageBox.information(
                self, "Shram Suvidha", "This row is already done. Skipped.")
            return
        self.shram_retry = 0
        self.shram_session = None  # Single: ஒவ்வொரு முறையும் logout + login கட்டாயம்
        self.shram_on_go()

    # ---------- Loop ----------
    def shram_start_loop(self):
        if self.shram_grid.rowCount() == 0:
            QMessageBox.warning(
                self, "Shram Suvidha", "Please load an Excel / CSV file first")
            return
        self.shram_loop_mode = True
        self.shram_session = None  # Loop இன் முதல் entry: logout + login கட்டாயம்
        self.shram_loop_rows = list(range(self.shram_grid.rowCount()))
        self.shram_btn_go.setEnabled(False)
        self.shram_btn_loop.setEnabled(False)
        self.shram_work_combo.setEnabled(False)
        self.shram_loop_next()

    def shram_loop_next(self):
        if not self.shram_loop_mode:
            return
        row = None
        while self.shram_loop_rows:
            r = self.shram_loop_rows.pop(0)
            if not self.shram_is_done(r):
                row = r
                break
        if row is None:
            self.shram_loop_mode = False
            self.shram_enable_go()
            self.setWindowTitle(f"{APP_TITLE} - Shram Suvidha - Loop completed")
            QMessageBox.information(self, "Shram Suvidha", "Completed")
            return

        self.setWindowTitle(
            f"{APP_TITLE} - Shram Suvidha - Loop {row + 1} / {self.shram_grid.rowCount()}")
        self.shram_grid.setCurrentCell(row, 0)
        self.shram_grid.selectRow(row)
        self.shram_grid_row = row
        self.shram_retry = 0
        self.shram_on_go()

    # ---------- ஒரு row இன் process தொடக்கம் ----------
    def shram_on_go(self):
        row = self.shram_grid.currentRow()
        if row < 0:
            self.shram_fail("Select Any One Row First")
            return

        def val(col):
            item = self.shram_grid.item(row, SHRAM_COLUMNS.index(col))
            return item.text().strip() if item else ""

        user_id = val("USER ID")
        password = val("PASSWORD")
        if not (user_id and password):
            self.shram_fail("Enter ID and Password")
            return

        self.shram_grid_row = row
        self.shram_creds = (user_id, password)
        self.shram_token += 1
        self.shram_running = True
        self.shram_pending = None
        self.shram_btn_go.setEnabled(False)
        self.shram_btn_loop.setEnabled(False)

        tok = self.shram_token

        # Loop: முந்தைய entry க்கும் அதே USER ID / PASSWORD என்றால் logout, login, reload இல்லை;
        # registrationOsh பக்கத்திலிருந்தே LIN தேடலைத் தொடர்
        if (self.shram_loop_mode and self.shram_session is not None
                and self.shram_session == self.shram_creds):
            self.shram_browser.page().runJavaScript(
                "location.href", lambda url: self.shram_on_reuse(tok, url))
            return

        self.shram_start_login_flow(tok)

    def shram_start_login_flow(self, tok):
        if tok != self.shram_token or not self.shram_running:
            return
        # 1) முதலில் Logout (ஏற்கனவே login இருந்தால்); பிறகு login page
        self.shram_session = None
        self.shram_stage = "prelogout"
        self.shram_browser.page().runJavaScript(
            SHRAM_LOGOUT_JS, lambda res: self.shram_on_prelogout(tok, res, 1))

    def shram_on_reuse(self, tok, url):
        if tok != self.shram_token or not self.shram_running:
            return
        u = str(url or "").lower()
        if "registrationosh" in u:
            self.shram_begin_table(False)       # reload இல்லாமல் அப்படியே தேடு
        elif u and "/login" not in u and not u.startswith("about:"):
            self.shram_open_registration()      # login இருக்கிறது; registrationOsh க்கு மட்டும் போ
        else:
            self.shram_start_login_flow(tok)    # session முடிந்துவிட்டது -> மீண்டும் login

    def shram_on_prelogout(self, tok, res, attempt):
        if tok != self.shram_token or not self.shram_running:
            return
        if res == "opened" and attempt == 1:
            # Dropdown திறந்தது -> 0.6 வினாடி கழித்து Logout ஐத் தேடி click
            QTimer.singleShot(600, lambda: self.shram_browser.page().runJavaScript(
                SHRAM_LOGOUT_JS,
                lambda r2: self.shram_on_prelogout(tok, r2, 2)))
            return
        if res == "clicked":
            # "Confirm Logout" window வரும் -> அதில் Logout button ஐ click
            QTimer.singleShot(600, lambda: self.shram_confirm_logout(tok, 0))
            return
        QTimer.singleShot(300, lambda: self.shram_open_login(tok))

    def shram_confirm_logout(self, tok, tries):
        if tok != self.shram_token or not self.shram_running:
            return

        def done(clicked):
            if tok != self.shram_token or not self.shram_running:
                return
            if clicked:
                # Logout ஆகி பக்கம் மாற நேரம் கொடு
                QTimer.singleShot(2500, lambda: self.shram_open_login(tok))
            elif tries < 8:  # window வர 0.5 வினாடி x 8 வரை காத்திரு
                QTimer.singleShot(500, lambda: self.shram_confirm_logout(tok, tries + 1))
            else:
                # Confirm window வரவில்லை -> அப்படியே login பக்கத்துக்குப் போ
                self.shram_open_login(tok)

        self.shram_browser.page().runJavaScript(SHRAM_LOGOUT_CONFIRM_JS, done)

    def shram_open_login(self, tok):
        if tok != self.shram_token or not self.shram_running:
            return
        self.shram_pending = self.shram_creds
        self.shram_load_fails = 0
        self.shram_stage = "login_page"
        self.shram_browser.setUrl(QUrl(SHRAM_LOGIN_URL))
        QTimer.singleShot(45000, lambda: self.shram_login_watchdog(tok))

    def shram_login_watchdog(self, tok):
        # 45 வினாடியில் login page load ஆகவில்லை என்றால்
        if (tok == self.shram_token and self.shram_running
                and self.shram_pending is not None):
            self.shram_pending = None
            self.shram_fail("Page failed to load", critical=True)

    # ---------- page load ஆன பிறகு ----------
    def on_shram_load_finished(self, ok):
        if self.shram_stage == "reg_reload":
            self.shram_stage = None
            QTimer.singleShot(1500, lambda: self.shram_begin_table(True))
            return

        if self.shram_stage == "reg_page":
            self.shram_stage = None
            tok = self.shram_token
            QTimer.singleShot(1500, lambda: self.shram_check_registration_page(tok))
            return

        if self.shram_pending is None or not self.shram_running:
            return
        if not ok:
            # setUrl மாறும்போது பழைய load இன் failure வரலாம்: 2 முறை பார்த்தபின் மட்டும் fail
            self.shram_load_fails += 1
            if self.shram_load_fails >= 2:
                self.shram_pending = None
                self.shram_fail("Page failed to load", critical=True)
            return

        user_id, password = self.shram_pending
        self.shram_pending = None
        self.shram_stage = None

        script = (SHRAM_LOGIN_JS
                  .replace("%UID%", json.dumps(user_id))
                  .replace("%PWD%", json.dumps(password)))
        self.shram_browser.page().runJavaScript(script)

        self.shram_status_checks = 0
        self.shram_last_status = None
        QTimer.singleShot(1000, self.shram_check_status)

    def shram_check_status(self):
        if not self.shram_running:
            return
        self.shram_browser.page().runJavaScript(
            "window.__shramStatus", self.shram_on_status)

    def shram_focus_captcha(self):
        self.shram_browser.setFocus()
        self.shram_browser.page().runJavaScript(SHRAM_FOCUS_JS)

    def shram_on_status(self, status):
        if not self.shram_running:
            return
        self.shram_status_checks += 1
        if status == "waiting_code":
            self.shram_last_status = "waiting_code"
            self.shram_focus_captcha()
        elif self.shram_last_status == "waiting_code" and status in (None, ""):
            # Submit க்குப் பிறகு பக்கம் reload ஆனது -> login முடிவைச் சரிபார்
            self.shram_last_status = None
            self.shram_login_checks = 0
            QTimer.singleShot(500, self.shram_check_login_result)
            return
        if status == "waiting_code" or (status in (None, "running") and self.shram_status_checks < 80):
            QTimer.singleShot(1000, self.shram_check_status)
            return

        if status == "done":
            self.shram_login_checks = 0
            QTimer.singleShot(300, self.shram_check_login_result)
            return

        if status == "code_timeout":
            self.shram_fail("Captcha was not entered within 30 seconds")
        elif status == "submit_not_found":
            self.shram_fail("Submit button not found")
        else:
            self.shram_fail(
                "Could not fill username/password "
                f"(status: {status})")

    # ---------- Submit க்குப் பிறகு: error / success கண்காணிப்பு ----------
    def shram_check_login_result(self):
        if not self.shram_running:
            return
        script = SHRAM_RESULT_JS.replace(
            "%PHRASES%",
            json.dumps(list(SHRAM_STOP_ERRORS + SHRAM_RETRY_ERRORS)))
        self.shram_browser.page().runJavaScript(script, self.shram_on_login_result)

    def shram_on_login_result(self, raw):
        if not self.shram_running:
            return
        self.shram_login_checks += 1
        try:
            res = json.loads(raw) if raw else {}
        except ValueError:
            res = {}

        if res.get("err"):
            self.shram_on_login_error(res["err"])
            return

        url = (res.get("url") or "").lower()
        if url and "/login" not in url:
            # Login வெற்றி -> 6) registrationOsh பக்கம்
            QTimer.singleShot(1000, self.shram_open_registration)
            return

        if self.shram_login_checks < 34:  # 34 x 0.3 வினாடி = சுமார் 10 வினாடி
            QTimer.singleShot(300, self.shram_check_login_result)
            return
        self.shram_on_login_error("Login failed")

    def shram_on_login_error(self, msg):
        low = msg.lower()
        # "... is required": 3 முறை வரை மீண்டும் முயற்சி
        if any(e in low for e in SHRAM_RETRY_ERRORS) and self.shram_retry < 3:
            self.shram_retry += 1
            self.shram_running = False
            self.shram_set_status(f"{msg} (retry {self.shram_retry})")
            self.save_shram_grid()
            QTimer.singleShot(1500, self.shram_on_go)  # அதே row ஐ மீண்டும் முயற்சி
            return
        # "Invalid Username or Password" / "User not found" / retry முடிந்தது
        self.shram_running = False
        self.shram_session = None
        self.shram_set_status(msg)
        self.save_shram_grid()
        if self.shram_loop_mode:
            QTimer.singleShot(1000, self.shram_loop_next)
        else:
            self.shram_enable_go()

    # ---------- 6) registrationOsh ----------
    def shram_open_registration(self):
        if not self.shram_running:
            return
        self.shram_stage = "reg_page"
        self.shram_browser.setUrl(QUrl(SHRAM_REG_URL))

    def shram_check_registration_page(self, tok):
        if tok != self.shram_token or not self.shram_running:
            return
        self.shram_browser.page().runJavaScript(
            "location.href", self.shram_on_registration_page)

    def shram_on_registration_page(self, url):
        if not self.shram_running:
            return
        if not url or "/login" in str(url).lower():
            self.shram_fail("Could not open the registration page")
            return

        # registrationOsh பக்கம் திறந்தது -> இந்த USER ID இன் session தொடர்கிறது
        self.shram_session = self.shram_creds
        self.shram_begin_table(False)

    # ==================================================================
    # registrationOsh: table -> Registration Number காலி என்றால் way1 (PDF download)
    # ==================================================================
    def shram_set_pdf_count(self):
        # Output\CIRCLE\MODULE\REGION folder இல் இந்த BRANCH CODE இன் PDF களை எண்ணு
        row = self.shram_grid_row
        code = self.shram_cell("BRANCH CODE")
        if not (0 <= row < self.shram_grid.rowCount()) or not code.isdigit():
            return
        parts = [self.shram_safe_name(self.shram_cell(c), "_")
                 for c in ("CIRCLE", "MODULE", "REGION")]
        folder = os.path.join(SHRAM_OUTPUT_DIR, *parts)
        pattern = re.compile(rf"0*{int(code)}([_-].*)?\.pdf", re.I)
        try:
            count = sum(1 for f in os.listdir(folder) if pattern.fullmatch(f))
        except OSError:  # folder இன்னும் உருவாகவில்லை
            count = 0
        col = SHRAM_COLUMNS.index("Count Of PDF")
        self.shram_grid.setItem(row, col, QTableWidgetItem(str(count)))
        self.shram_grid.resizeColumnToContents(col)
        self.fit_shram_table_width()

    def shram_export_region_xlsx(self):
        # இந்த row இன் REGION க்கு உரிய எல்லா rows ஐயும் xlsx ஆக எழுது
        row = self.shram_grid_row
        if not (0 <= row < self.shram_grid.rowCount()):
            return

        def text(r, col):
            item = self.shram_grid.item(r, SHRAM_COLUMNS.index(col))
            return item.text() if item else ""

        keys = ("CIRCLE", "MODULE", "REGION")

        def region_of(r):
            return [self.shram_safe_name(text(r, c), "_") for c in keys]

        parts = region_of(row)
        folder = os.path.join(SHRAM_OUTPUT_DIR, *parts)
        path = os.path.join(folder, "_".join(parts) + ".xlsx")
        try:
            from openpyxl import Workbook
            from openpyxl.utils import get_column_letter

            wb = Workbook()
            ws = wb.active
            ws.append(SHRAM_COLUMNS)
            rows = [r for r in range(self.shram_grid.rowCount())
                    if region_of(r) == parts]
            for sn, r in enumerate(rows, start=1):
                for c, col in enumerate(SHRAM_COLUMNS, start=1):
                    value = sn if col == "Sn" else text(r, col)
                    cell = ws.cell(row=sn + 1, column=c, value=value)
                    if isinstance(value, str):
                        cell.data_type = "s"  # text ஆகவே வைக்க (முழு எண் தெரியும்)
            for c, cells in enumerate(ws.columns, start=1):
                width = max(len(str(x.value or "")) for x in cells)
                ws.column_dimensions[get_column_letter(c)].width = width + 3
            os.makedirs(folder, exist_ok=True)
            wb.save(path)
        except Exception as e:
            # Loop நிற்காமல் இருக்க non-modal message
            self.shram_xlsx_box = QMessageBox(
                QMessageBox.Warning, "Shram Suvidha",
                f"Could not save the Excel file (is it open?):\n{path}\n{e}",
                QMessageBox.Ok, self)
            self.shram_xlsx_box.setModal(False)
            self.shram_xlsx_box.show()

    def shram_finish_row(self, status):
        # இந்த row இன் process முடிவு: STATUS எழுதி, Loop என்றால் அடுத்த row க்கு
        self.shram_running = False
        self.shram_dl_expected = False
        self.shram_set_status(status)
        self.shram_set_pdf_count()
        self.save_shram_grid()
        self.shram_export_region_xlsx()
        if self.shram_loop_mode:
            QTimer.singleShot(1000, self.shram_loop_next)
        else:
            self.shram_enable_go()
            QMessageBox.information(self, "Shram Suvidha", status)

    def shram_begin_table(self, resume):
        if not self.shram_running:
            return
        self.shram_resume = resume
        self.shram_table_polls = 0
        self.shram_size_done = False
        self.shram_search_retry = False
        if not resume:
            self.shram_reloaded = False
            self.shram_downloaded = 0
            self.shram_failed = 0
            self.shram_skipped = 0
            self.shram_last_err = ""
            self.shram_regnos = []
        self.shram_browser.page().runJavaScript(SHRAM_HOOK_JS)
        QTimer.singleShot(1000, self.shram_poll_table)

    def shram_poll_table(self):
        if not self.shram_running:
            return
        script = SHRAM_TABLE_JS.replace("%HELPER%", SHRAM_TBL_HELPER)
        self.shram_browser.page().runJavaScript(script, self.shram_on_table)

    def shram_on_table(self, raw):
        if not self.shram_running:
            return
        self.shram_table_polls += 1
        try:
            res = json.loads(raw) if raw else {}
        except ValueError:
            res = {}
        rows = res.get("rows") or []

        if res.get("found") and rows:
            if not self.shram_size_done:
                # முதலில் rows per page = 100; பிறகு தேடலைத் தொடங்கு
                self.shram_size_done = True
                self.shram_browser.page().runJavaScript(
                    SHRAM_SIZE_JS, self.shram_on_size)
                return
            if self.shram_resume:
                self.shram_resume = False
                QTimer.singleShot(500, self.shram_next_download)
            else:
                self.shram_process_rows(rows)
            return

        if res.get("found") and (res.get("regIdx", -1) < 0
                                 or res.get("nameIdx", -1) < 0):
            if self.shram_table_polls >= 5:
                self.shram_finish_row(
                    "Registration Number / Establishment Name column not found")
                return
        elif res.get("notfound") and self.shram_table_polls >= 2:
            self.shram_finish_row("Records Not Found")
            return

        if self.shram_table_polls < 25:  # 25 x 1 வினாடி வரை table க்காகக் காத்திரு
            QTimer.singleShot(1000, self.shram_poll_table)
            return
        self.shram_finish_row("Records Not Found")

    @staticmethod
    def shram_lin_key(s):
        # LIN ஒப்பீடு: இடைவெளி, "-" நீக்கி சிறிய எழுத்தில்
        return re.sub(r"[\s\-]+", "", s or "").lower()

    def shram_on_size(self, res):
        if not self.shram_running:
            return
        # "changed": table மீண்டும் வரைய நேரம் கொடு
        QTimer.singleShot(2000 if res == "changed" else 300, self.shram_poll_table)

    def shram_process_rows(self, rows):
        self.shram_rows = rows

        # form table இன் இந்த row இன் LIN ஐ website table இல் தேடு
        lin = self.shram_cell("LIN")
        key = self.shram_lin_key(lin)
        if not key:
            self.shram_finish_row("LIN is empty")
            return
        match = None
        for r in rows:
            if key in self.shram_lin_key(r.get("txt", "")):
                match = dict(r)
                break
        if match is None:
            if not self.shram_search_retry:
                # table இன்னும் புதுப்பிக்கப்படாமல் இருக்கலாம்: ஒருமுறை மீண்டும் படித்துத் தேடு
                self.shram_search_retry = True
                QTimer.singleShot(2000, self.shram_poll_table)
                return
            self.shram_finish_row(f"LIN not found in table ({lin})")
            return

        # website table இன் Acknowledgement Number ஐ form table இல் சேமி (way1 / way2 இரண்டிலும்)
        self.shram_save_ack(match.get("ack"))

        # 1 row = 1 Action button:
        #   Registration Number காலி (அல்லது "-") = way1 : View Registration Application
        #   Registration Number உள்ளது          = way2 : Registration Certificate
        empty = re.fullmatch(r"[\s\-]*", match.get("reg", "")) is not None
        match["mode"] = "way1" if empty else "way2"
        self.shram_todo = [match]
        self.shram_skipped = 0
        self.shram_pos = 0
        self.shram_next_download()

    def shram_save_ack(self, ack):
        # website table இல் உள்ளதை அப்படியே (காலி / "-" உட்பட) form table இல் எழுது; பழைய மதிப்பை overwrite
        if ack is None:  # website table இல் இந்த column இல்லை
            return
        row = self.shram_grid_row
        if 0 <= row < self.shram_grid.rowCount():
            col = SHRAM_COLUMNS.index("Acknowledgement Number")
            self.shram_grid.setItem(row, col, QTableWidgetItem(str(ack).strip()))
            self.shram_grid.resizeColumnToContents(col)
            self.fit_shram_table_width()
            self.save_shram_grid()

    def shram_save_regno(self, reg):
        # way2: website table இன் Registration Number ஐ form table இல் சேமி
        reg = (reg or "").strip()
        if not reg or reg in self.shram_regnos:
            return
        self.shram_regnos.append(reg)
        row = self.shram_grid_row
        if 0 <= row < self.shram_grid.rowCount():
            col = SHRAM_COLUMNS.index("Registration Number")
            self.shram_grid.setItem(
                row, col, QTableWidgetItem(", ".join(self.shram_regnos)))
            self.shram_grid.resizeColumnToContents(col)
            self.fit_shram_table_width()
            self.save_shram_grid()

    def shram_cell(self, col):
        item = self.shram_grid.item(self.shram_grid_row, SHRAM_COLUMNS.index(col))
        return item.text().strip() if item else ""

    @staticmethod
    def shram_safe_name(s, default):
        s = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", s or "")
        s = re.sub(r"\s+", " ", s).strip().strip(".").strip()
        return s[:100].strip() or default

    def shram_pdf_base(self, name):
        # "SBI HLC TIRUVANNAMALAI BR - 65215"  ->  "65215-SBI HLC TIRUVANNAMALAI BR"
        #   கடைசியில் வரும் எண் = brcode ; அதற்கு முன் உள்ளது = brname (symbols நீக்கப்படும்)
        name = re.sub(r"\s+", " ", name or "").strip()
        m = re.search(r"(\d+)\s*$", name)
        if m:
            code = m.group(1)
            brname = re.sub(r"[^\w\s]|_", "", name[:m.start()])
            brname = re.sub(r"\s+", " ", brname).strip()
            return f"{code}_{brname}"[:120].strip() if brname else code
        # கடைசியில் எண் இல்லையென்றால் முழு பெயரையே (தவறான எழுத்துகள் நீக்கி) பயன்படுத்து
        return self.shram_safe_name(name, "Unnamed")

    @staticmethod
    def shram_unique_path(folder, base):
        # பெயர்.pdf இருந்தால் பெயர்_1.pdf, பெயர்_2.pdf ...
        path = os.path.join(folder, base + ".pdf")
        n = 0
        while os.path.exists(path):
            n += 1
            path = os.path.join(folder, f"{base}_{n}.pdf")
        return path

    def shram_finish_downloads(self):
        parts = []
        if self.shram_downloaded:
            parts.append(f"{self.shram_downloaded} PDF(s) downloaded")
        if self.shram_failed:
            parts.append(f"{self.shram_failed} failed ({self.shram_last_err})")
        if self.shram_skipped:
            parts.append(
                f"{self.shram_skipped} skipped (Registration Number available)")
        status = ", ".join(parts)
        if self.shram_downloaded and not self.shram_failed:
            status = "Done - " + status
        self.shram_finish_row(status)

    def shram_next_download(self):
        if not self.shram_running:
            return
        if self.shram_pos >= len(self.shram_todo):
            self.shram_finish_downloads()
            return
        self.shram_cur = self.shram_todo[self.shram_pos]
        self.shram_pos += 1
        if self.shram_cur.get("mode") == "way2":
            self.shram_save_regno(self.shram_cur.get("reg", ""))

        # Folder: Output\CIRCLE\MODULE\REGION ; பெயர்: <Establishment Name>.pdf
        parts = [self.shram_safe_name(self.shram_cell(c), "_")
                 for c in ("CIRCLE", "MODULE", "REGION")]
        self.shram_dir = os.path.join(SHRAM_OUTPUT_DIR, *parts)
        self.shram_base = self.shram_pdf_base(self.shram_cur.get("name", ""))
        if self.shram_cur.get("mode") == "way2":  # website table இல் Registration Number உள்ளது
            self.shram_base += "_OSH"
        try:
            os.makedirs(self.shram_dir, exist_ok=True)
        except OSError as e:
            self.shram_row_failed(f"Could not create folder: {e}")
            return

        self.shram_pdf_saved = False
        self.shram_dl_expected = True
        self.shram_generated = False
        self.shram_gen_attempts = 0
        self.shram_regen_polls = 0
        self.shram_item_tries = 0
        self.shram_browser.page().runJavaScript(SHRAM_RESET_BLOB_JS)
        self.shram_click_action()

    def shram_click_action(self):
        script = (SHRAM_ACTION_JS.replace("%HELPER%", SHRAM_TBL_HELPER)
                  .replace("%KEY%", json.dumps(self.shram_lin_key(self.shram_cell("LIN"))))
                  .replace("%IDX%", str(int(self.shram_cur["i"]))))
        self.shram_browser.page().runJavaScript(script, self.shram_on_action)

    def shram_row_failed(self, msg):
        self.shram_failed += 1
        self.shram_last_err = msg
        self.shram_dl_expected = False
        QTimer.singleShot(500, self.shram_next_download)

    def shram_on_action(self, res):
        if not self.shram_running:
            return
        if res == "ok":
            QTimer.singleShot(700, self.shram_click_item)
            return
        if res == "no_table" and not self.shram_reloaded:
            # பக்கம் மாறியிருக்கலாம்: ஒருமுறை registrationOsh ஐ மீண்டும் load செய்து இதே row ஐத் தொடர்
            self.shram_reloaded = True
            self.shram_pos -= 1
            self.shram_stage = "reg_reload"
            self.shram_browser.setUrl(QUrl(SHRAM_REG_URL))
            return
        if res in ("no_row", "no_button") and self.shram_regen_polls < 20:
            # Table புதுப்பிக்கப்படுகிறது (loading): 1.5 வினாடி கழித்து மீண்டும் முயல்
            self.shram_regen_polls += 1
            QTimer.singleShot(1500, self.shram_regen_poll)
            return
        self.shram_row_failed(f"Action button not found ({res})")

    def shram_click_item(self):
        if not self.shram_running:
            return
        option = ("registration certificate"
                  if self.shram_cur and self.shram_cur.get("mode") == "way2"
                  else "view registration application")
        way2 = bool(self.shram_cur and self.shram_cur.get("mode") == "way2")
        # way2: "Registration Certificate" இல்லையென்றால் "Generate Certificate" (ஒருமுறை மட்டும்)
        alt = "generate certificate" if (way2 and not self.shram_generated) else ""
        script = (SHRAM_ITEM_JS.replace("%OPTION%", json.dumps(option))
                  .replace("%ALT%", json.dumps(alt)))
        self.shram_browser.page().runJavaScript(script, self.shram_on_item)

    def shram_on_item(self, ok):
        if not self.shram_running:
            return
        if ok == "alt":
            # "Generate Certificate" click ஆனது: process முடிந்ததும் Registration Certificate மூலம் download
            self.shram_generated = True
            self.shram_gen_attempts = 0
            QTimer.singleShot(4000, self.shram_after_generate)
            return
        if ok:
            self.shram_blob_polls = 0
            QTimer.singleShot(800, self.shram_poll_blob)
        elif self.shram_item_tries < 8:
            self.shram_item_tries += 1
            QTimer.singleShot(500, self.shram_click_item)
        elif self.shram_generated and self.shram_gen_attempts < 10:
            # Certificate இன்னும் தயாராகவில்லை: 3 வினாடி கழித்து மீண்டும் முயல் (10 முறை வரை)
            self.shram_gen_attempts += 1
            QTimer.singleShot(3000, self.shram_after_generate)
        else:
            way2 = self.shram_cur and self.shram_cur.get("mode") == "way2"
            if way2 and self.shram_generated:
                msg = "Registration Certificate not available after Generate Certificate"
            elif way2:
                msg = "Registration Certificate / Generate Certificate option not found"
            else:
                msg = "View Registration Application option not found"
            # தெரியும் dropdown உரைகளையும் சேர்த்து status இல் காட்டு (சரிசெய்ய உதவும்)
            self.shram_browser.page().runJavaScript(
                SHRAM_MENU_DIAG_JS,
                lambda d: self.shram_row_failed(f"{msg} [menu: {str(d or '')[:120]}]"))

    def shram_after_generate(self):
        # Generate Certificate க்குப் பிறகு table மீண்டும் வரையப்படும்: தயாராகும் வரை காத்திரு
        if not self.shram_running:
            return
        self.shram_item_tries = 0
        self.shram_regen_polls = 0
        self.shram_regen_poll()

    def shram_regen_poll(self):
        if not self.shram_running:
            return
        # Refresh ஆனால் rows per page 10 ஆக மாறியிருக்கலாம்: மீண்டும் 100 அமை
        self.shram_browser.page().runJavaScript(
            SHRAM_SIZE_JS, self.shram_regen_after_size)

    def shram_regen_after_size(self, res):
        if not self.shram_running:
            return
        QTimer.singleShot(2000 if res == "changed" else 100, self.shram_regen_read)

    def shram_regen_read(self):
        if not self.shram_running:
            return
        script = SHRAM_TABLE_JS.replace("%HELPER%", SHRAM_TBL_HELPER)
        self.shram_browser.page().runJavaScript(script, self.shram_on_regen_table)

    def shram_on_regen_table(self, raw):
        if not self.shram_running:
            return
        try:
            res = json.loads(raw) if raw else {}
        except ValueError:
            res = {}
        key = self.shram_lin_key(self.shram_cell("LIN"))
        match = None
        for r in res.get("rows") or []:
            if key and key in self.shram_lin_key(r.get("txt", "")):
                match = r
                break
        if match is None:
            # Table இன்னும் வரவில்லை / loading: மீண்டும் முயல் (20 x 1.5 வினாடி)
            if self.shram_regen_polls < 20:
                self.shram_regen_polls += 1
                QTimer.singleShot(1500, self.shram_regen_poll)
            else:
                self.shram_row_failed("LIN row not found after the table refresh")
            return
        self.shram_cur["i"] = match["i"]
        if match.get("reg"):
            self.shram_cur["reg"] = match["reg"]
            self.shram_save_regno(match["reg"])
        # Action ஐ மீண்டும் click -> Registration Certificate ஐத் தேடு
        self.shram_click_action()

    # ---------- PDF (blob) ஐப் பிடித்து save ----------
    def shram_poll_blob(self):
        if not self.shram_running or self.shram_pdf_saved:
            return
        self.shram_blob_polls += 1
        self.shram_browser.page().runJavaScript(
            SHRAM_BLOB_INFO_JS, self.shram_on_blob_info)

    def shram_on_blob_info(self, info):
        if not self.shram_running or self.shram_pdf_saved:
            return
        size = 0
        try:
            size = int(str(info or "0").split("|")[0] or 0)
        except ValueError:
            pass
        if size > 0:
            self.shram_b64_polls = 0
            self.shram_browser.page().runJavaScript(SHRAM_BLOB_READ_JS)
            QTimer.singleShot(300, self.shram_poll_b64)
        elif self.shram_blob_polls < 60:  # 60 x 0.5 வினாடி = 30 வினாடி
            QTimer.singleShot(500, self.shram_poll_blob)
        else:
            self.shram_row_failed("PDF not received")

    def shram_poll_b64(self):
        if not self.shram_running or self.shram_pdf_saved:
            return
        self.shram_b64_polls += 1
        self.shram_browser.page().runJavaScript(
            "window.__shramB64Done", self.shram_on_b64_done)

    def shram_on_b64_done(self, done):
        if not self.shram_running or self.shram_pdf_saved:
            return
        if done is True:
            self.shram_browser.page().runJavaScript(
                "window.__shramB64.length", self.shram_on_b64_len)
        elif done == "error" or self.shram_b64_polls >= 100:
            self.shram_row_failed("Could not read the PDF")
        else:
            QTimer.singleShot(300, self.shram_poll_b64)

    def shram_on_b64_len(self, n):
        self.shram_b64_parts = []
        self.shram_b64_total = int(n or 0)
        self.shram_b64_pos = 0
        self.shram_fetch_chunk()

    def shram_fetch_chunk(self):
        if not self.shram_running or self.shram_pdf_saved:
            return
        # 800000 = 4 இன் மடங்கு (base64 துண்டுகள் சரியாக இணைய)
        self.shram_browser.page().runJavaScript(
            f"window.__shramB64.substr({self.shram_b64_pos}, 800000)",
            self.shram_on_chunk)

    def shram_on_chunk(self, part):
        if not self.shram_running or self.shram_pdf_saved:
            return
        self.shram_b64_parts.append(part or "")
        self.shram_b64_pos += 800000
        if self.shram_b64_pos < self.shram_b64_total:
            self.shram_fetch_chunk()
            return
        try:
            data = base64.b64decode("".join(self.shram_b64_parts))
        except (ValueError, TypeError):
            self.shram_row_failed("Could not decode the PDF")
            return
        if not data.startswith(b"%PDF"):
            self.shram_row_failed("Received file is not a PDF")
            return
        path = self.shram_unique_path(self.shram_dir, self.shram_base)
        try:
            with open(path, "wb") as f:
                f.write(data)
        except OSError as e:
            self.shram_row_failed(f"Could not save PDF: {e}")
            return
        self.shram_pdf_done()

    def shram_pdf_done(self):
        self.shram_pdf_saved = True
        self.shram_dl_expected = False
        self.shram_downloaded += 1
        QTimer.singleShot(800, self.shram_next_download)

    # ---------- தளம் நேரடி download ஆகக் கொடுத்தால் (blob க்குப் பதில்) ----------
    def shram_on_download(self, download):
        if not self.shram_dl_expected or self.shram_pdf_saved:
            download.cancel()
            return
        self.shram_pdf_saved = True  # இரண்டு முறை save ஆவதைத் தடு
        path = self.shram_unique_path(self.shram_dir, self.shram_base)
        download.setDownloadDirectory(os.path.dirname(path))
        download.setDownloadFileName(os.path.basename(path))
        download.isFinishedChanged.connect(
            lambda d=download: self.shram_on_download_finished(d))
        download.accept()

    def shram_on_download_finished(self, download):
        if not self.shram_running:
            return
        if download.state() == QWebEngineDownloadRequest.DownloadCompleted:
            self.shram_pdf_saved = False
            self.shram_pdf_done()
        else:
            self.shram_pdf_saved = False
            self.shram_row_failed("PDF download failed")

    def closeEvent(self, event):
        self.save_grid()
        self.save_shram_grid()  # NEW
        event.accept()

    def pdf_dir(self):
        return PAYMENT_DIR if self.current_work == "Payment Details" else DOWNLOAD_DIR

    def make_stem(self, ymd):
        # <Branch Code>_<முந்தைய மாதம் அதன் ஆண்டு>, எ.கா. 3678_Sep 2026
        mons = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        ymd = int(ymd)
        y, m = ymd // 10000, (ymd // 100) % 100
        m -= 1
        if m == 0:
            m, y = 12, y - 1
        return f"{self.branch_code}_{mons[m - 1]} {y}"

    def pdf_name(self):
        # Folder இல் ஏற்கனவே உள்ள கோப்புகளைப் பார்; replace ஆகாமல் (மிகப்பெரிய எண் + 1) இல் புதிய கோப்பு
        # "பெயர்.pdf" = 0, "பெயர்_1.pdf" = 1, "பெயர்_2.pdf" = 2 ...
        stem = self.pdf_stem or self.base_name
        sfx = "_AO" if self.current_work == "Payment Details" else ""
        pat = re.compile(
            r"^" + re.escape(stem) + r"(?:_(\d+))?"
            + re.escape(sfx) + r"\.pdf$", re.I)
        nums = []
        try:
            for f in os.listdir(self.pdf_dir()):
                m = pat.match(f)
                if m:
                    nums.append(int(m.group(1)) if m.group(1) else 0)
        except OSError:
            pass
        if not nums:
            # ஒரே பெயருக்கு பல PDF வந்தால் _1 இலிருந்து; ஒன்று மட்டும் என்றால் எண் இல்லை
            if self.stem_counts.get(stem, 1) > 1:
                return f"{stem}_1{sfx}.pdf"
            return f"{stem}{sfx}.pdf"
        return f"{stem}_{max(nums) + 1}{sfx}.pdf"

    def save_challan_pdf(self):
        os.makedirs(self.pdf_dir(), exist_ok=True)
        path = os.path.join(self.pdf_dir(), self.pdf_name())

        # 20 வினாடியில் PDF சேமிக்கப்படாவிட்டால் list க்குத் திரும்பு
        self.token += 1
        t = self.token
        QTimer.singleShot(20000, lambda: self.challan_timeout(t))

        layout = QPageLayout(
            QPageSize(QPageSize.A4), QPageLayout.Portrait,
            QMarginsF(10, 10, 10, 10), QPageLayout.Millimeter)
        self.pdf_path = path
        self.browser.page().printToPdf(path, layout)

    def on_pdf_saved(self, path, ok):
        # பழைய / இரட்டை signal ஐ புறக்கணி (அதே PDF இரண்டு முறை கணக்காவதைத் தடுக்க)
        if (not self.pdf_path or os.path.basename(str(path)).lower()
                != os.path.basename(self.pdf_path).lower()):
            return
        self.pdf_path = ""
        self.download_done = True
        if ok:
            self.done_count += 1
            self.update_download_count()  # Challan: "Challan Download Status", AO: "AO Details"
            if self.current_work == "Payment Details" and self.pay_cur:
                self.pay_cur["dl"] = "Success"
        QTimer.singleShot(1000, self.go_back_to_list)

    def challan_timeout(self, t):
        if t == self.token and not self.download_done:
            self.pdf_path = ""  # தாமதமாக வரும் signal ஐ புறக்கணி
            self.go_back_to_list()

    def go_back_to_list(self):
        if self.current_work == "Payment Details":
            self.next_pay_challan()
            return
        self.next_challan()  # list reload இல்லை: அடுத்த Challan link க்கு நேராகப் போ

    def show_diag(self, info):
        if self.loop_mode:
            self.fail("Payment table not found")
            return
        QMessageBox.warning(
            self, "VAT", "Payment table not found\n\n" + str(info))

    # ---------- download கையாளுதல் (தேவைப்பட்டால் மட்டும்) ----------
    def on_download_requested(self, download):
        if self.shram_running:  # NEW: Shram Suvidha ஓடும்போது அதன் கையாளுதலுக்கு
            self.shram_on_download(download)
            return
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)

        download.setDownloadDirectory(DOWNLOAD_DIR)
        download.setDownloadFileName(self.pdf_name())
        download.isFinishedChanged.connect(
            lambda d=download: self.on_download_finished(d))
        download.accept()

    def on_download_finished(self, download):
        self.download_done = True
        if download.state() == QWebEngineDownloadRequest.DownloadCompleted:
            self.done_count += 1
            self.update_download_count()
        QTimer.singleShot(1000, self.go_back_to_list)




if __name__ == "__main__":
    # webview மறைந்திருக்கும்போதும் process வேகம் குறையாமல் இருக்க
    _flags = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "")
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = (
        _flags + " --disable-background-timer-throttling"
        " --disable-renderer-backgrounding"
        " --disable-backgrounding-occluded-windows"
        " --disable-features=IntensiveWakeUpThrottling").strip()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    light_palette = QPalette()
    light_palette.setColor(QPalette.Window, QColor("#FAFAFA"))
    light_palette.setColor(QPalette.WindowText, QColor("#333333"))
    light_palette.setColor(QPalette.Base, QColor("#FFFFFF"))
    light_palette.setColor(QPalette.AlternateBase, QColor("#FFF5F5"))
    light_palette.setColor(QPalette.Text, QColor("#333333"))
    light_palette.setColor(QPalette.Button, QColor("#FFFFFF"))
    light_palette.setColor(QPalette.ButtonText, QColor("#C62828"))
    light_palette.setColor(QPalette.Highlight, QColor("#FFEBEE"))
    light_palette.setColor(QPalette.HighlightedText, QColor("#C62828"))
    app.setPalette(light_palette)

    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)
    if not check_expiry():
        sys.exit(1)
    names = load_names()
    if not names:
        reason = ("name.txt was not found." if names is None
                  else "name.txt has no names.")
        QMessageBox.critical(
            None, "VAT",
            reason + "\n\n"
            "First create this text file:\n" + NAME_FILE + "\n\n"
            "Then type the user names in it (one name per line) and save it.\n"
            "Then open the application again.")
        sys.exit(1)

    window = VATWindow(names)
    window.show()
    sys.exit(app.exec())