# -*- coding: utf-8 -*-
"""
SAWTAK Demo - Vercel Deployment v2
"""
import json
import base64
from pathlib import Path
from flask import Flask, render_template_string, request, jsonify, redirect

# Base directory for this file
BASE_DIR = Path(__file__).parent

# Load logo
logo_path = BASE_DIR / "sawtak_logo_v2.png"
with open(logo_path, "rb") as f:
    logo_base64 = base64.b64encode(f.read()).decode()

# Load pre-computed results
results_path = BASE_DIR / "precomputed_results.json"
with open(results_path, 'r', encoding='utf-8') as f:
    PRECOMPUTED = json.load(f)

SAMPLE_LIST = list(PRECOMPUTED.keys())

app = Flask(__name__)

# Middleware to handle Vercel's /api prefix
class StripApiPrefix:
    def __init__(self, app):
        self.app = app
    def __call__(self, environ, start_response):
        path = environ.get('PATH_INFO', '')
        if path.startswith('/api/index'):
            environ['PATH_INFO'] = path.replace('/api/index', '', 1) or '/'
        elif path.startswith('/api'):
            environ['PATH_INFO'] = path.replace('/api', '', 1) or '/'
        return self.app(environ, start_response)

app.wsgi_app = StripApiPrefix(app.wsgi_app)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SAWTAK - Your Voice, Understood</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }

        :root {
            --bg: #0d1b2a;
            --bg2: #1b3a4b;
            --accent: #4fd1c5;
            --accent2: #319795;
            --error: #f56565;
            --success: #48bb78;
            --warn: #ecc94b;
            --text: #e2e8f0;
            --dim: #718096;
        }

        html, body {
            font-family: 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(160deg, var(--bg) 0%, var(--bg2) 100%);
            color: var(--text);
            overflow: hidden;
            height: 100%;
            width: 100%;
            margin: 0;
            padding: 0;
        }

        /* Each page is absolutely positioned */
        .page {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 30px;
            opacity: 0;
            transform: translateX(100%);
            transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.6s ease;
            pointer-events: none;
        }

        .page.active {
            opacity: 1;
            transform: translateX(0);
            pointer-events: auto;
        }

        .page.exit-left {
            transform: translateX(-100%);
            opacity: 0;
        }

        /* ===== PAGE 1: LANDING ===== */
        .landing .logo {
            width: 260px;
            filter: drop-shadow(0 0 50px rgba(79, 209, 197, 0.4));
            animation: float 4s ease-in-out infinite;
            margin-bottom: 5px;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-12px); }
        }

        .landing .tagline {
            color: var(--accent);
            font-size: 1.1em;
            letter-spacing: 5px;
            text-transform: uppercase;
            margin-bottom: 40px;
            font-weight: 300;
        }

        .stats {
            display: flex;
            gap: 25px;
            margin-bottom: 40px;
        }

        .stat {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(79,209,197,0.25);
            border-radius: 14px;
            padding: 20px 35px;
            text-align: center;
            transition: all 0.3s;
        }

        .stat:hover {
            background: rgba(255,255,255,0.08);
            transform: translateY(-4px);
            border-color: var(--accent);
        }

        .stat-num {
            font-size: 2.2em;
            font-weight: 700;
            color: var(--accent);
            display: block;
        }

        .stat-lbl {
            color: var(--dim);
            font-size: 0.8em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .btn {
            background: linear-gradient(135deg, var(--accent), var(--accent2));
            color: var(--bg);
            font-size: 1.1em;
            font-weight: 700;
            padding: 16px 55px;
            border: none;
            border-radius: 50px;
            letter-spacing: 3px;
            text-transform: uppercase;
            cursor: pointer;
            box-shadow: 0 10px 40px rgba(79,209,197,0.35);
            transition: all 0.3s;
        }

        .btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 50px rgba(79,209,197,0.45);
        }

        /* Inner content wrapper - centered with margin auto */
        .inner {
            display: flex;
            flex-direction: column;
            align-items: center;
            width: 90%;
            max-width: 700px;
            margin: 0 auto;
        }

        /* ===== PAGE 2: ENROLLMENT ===== */

        .page-header {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
            margin-bottom: 30px;
            width: 100%;
        }

        .page-header img { height: 50px; }
        .page-header span { font-size: 1.6em; font-weight: 700; letter-spacing: 4px; }

        .card {
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
            width: 100%;
        }

        .card-title {
            font-size: 1.2em;
            font-weight: 600;
            margin-bottom: 15px;
            color: var(--accent);
        }

        .speaker-box {
            background: rgba(79,209,197,0.1);
            border: 2px solid var(--accent);
            border-radius: 14px;
            padding: 20px;
            text-align: center;
            margin: 20px 0;
        }

        .speaker-name { font-size: 1.2em; font-weight: 600; color: var(--accent); }
        .speaker-info { color: var(--dim); font-size: 0.9em; margin-top: 5px; }

        .info-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-top: 20px;
        }

        .info-item {
            background: rgba(255,255,255,0.05);
            border-radius: 10px;
            padding: 12px;
            text-align: center;
        }

        .info-num { font-size: 1.4em; font-weight: 700; color: var(--accent); }
        .info-lbl { font-size: 0.7em; color: var(--dim); text-transform: uppercase; }

        .btn-row {
            display: flex;
            gap: 15px;
            justify-content: center;
            margin-top: 25px;
            width: 100%;
        }

        .btn-secondary {
            background: rgba(255,255,255,0.08);
            color: var(--text);
            font-size: 0.95em;
            padding: 12px 35px;
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 30px;
            cursor: pointer;
            transition: all 0.3s;
        }

        .btn-secondary:hover { background: rgba(255,255,255,0.12); }

        .btn-next {
            background: linear-gradient(135deg, var(--accent), var(--accent2));
            color: var(--bg);
            font-size: 0.95em;
            font-weight: 700;
            padding: 12px 45px;
            border: none;
            border-radius: 30px;
            letter-spacing: 2px;
            cursor: pointer;
            box-shadow: 0 8px 30px rgba(79,209,197,0.3);
            transition: all 0.3s;
        }

        .btn-next:hover { transform: translateY(-2px); }

        /* ===== PAGE 3: TEST ===== */
        .test-page .inner {
            max-width: 1000px;
            width: 95%;
        }

        .test-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            width: 100%;
            margin-bottom: 20px;
        }

        .input-row {
            display: flex;
            gap: 15px;
            align-items: center;
            margin-bottom: 20px;
            width: 100%;
        }

        /* Custom Dropdown Styles */
        .custom-dropdown {
            flex: 1;
            position: relative;
        }

        .dropdown-selected {
            padding: 14px 18px;
            background: linear-gradient(135deg, rgba(27,58,75,0.9), rgba(13,27,42,0.9));
            border: 2px solid rgba(79,209,197,0.4);
            border-radius: 14px;
            color: var(--text);
            font-size: 1em;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: all 0.3s ease;
            backdrop-filter: blur(10px);
        }

        .dropdown-selected:hover {
            border-color: var(--accent);
            background: linear-gradient(135deg, rgba(79,209,197,0.15), rgba(27,58,75,0.9));
            box-shadow: 0 4px 20px rgba(79,209,197,0.2);
        }

        .dropdown-selected.open {
            border-color: var(--accent);
            border-radius: 14px 14px 0 0;
            box-shadow: 0 4px 20px rgba(79,209,197,0.3);
        }

        .dropdown-arrow {
            width: 0;
            height: 0;
            border-left: 6px solid transparent;
            border-right: 6px solid transparent;
            border-top: 6px solid var(--accent);
            transition: transform 0.3s ease;
        }

        .dropdown-selected.open .dropdown-arrow {
            transform: rotate(180deg);
        }

        .dropdown-options {
            position: absolute;
            top: 100%;
            left: 0;
            right: 0;
            background: linear-gradient(180deg, rgba(13,27,42,0.98), rgba(27,58,75,0.98));
            border: 2px solid var(--accent);
            border-top: none;
            border-radius: 0 0 14px 14px;
            max-height: 0;
            overflow: hidden;
            z-index: 100;
            transition: max-height 0.3s ease, box-shadow 0.3s ease;
            backdrop-filter: blur(10px);
        }

        .dropdown-options.open {
            max-height: 300px;
            overflow-y: auto;
            box-shadow: 0 10px 30px rgba(0,0,0,0.4);
        }

        .dropdown-options::-webkit-scrollbar {
            width: 8px;
        }

        .dropdown-options::-webkit-scrollbar-track {
            background: rgba(255,255,255,0.05);
            border-radius: 4px;
        }

        .dropdown-options::-webkit-scrollbar-thumb {
            background: var(--accent2);
            border-radius: 4px;
        }

        .dropdown-option {
            padding: 14px 18px;
            color: var(--text);
            cursor: pointer;
            transition: all 0.2s ease;
            border-bottom: 1px solid rgba(79,209,197,0.1);
            position: relative;
            overflow: hidden;
        }

        .dropdown-option::before {
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            height: 100%;
            width: 3px;
            background: var(--accent);
            transform: scaleY(0);
            transition: transform 0.2s ease;
        }

        .dropdown-option:hover {
            background: linear-gradient(90deg, rgba(79,209,197,0.2), transparent);
            padding-left: 25px;
        }

        .dropdown-option:hover::before {
            transform: scaleY(1);
        }

        .dropdown-option:last-child {
            border-bottom: none;
            border-radius: 0 0 12px 12px;
        }

        .dropdown-option.selected {
            background: linear-gradient(90deg, rgba(79,209,197,0.25), transparent);
            color: var(--accent);
            font-weight: 600;
        }

        .dropdown-option.selected::before {
            transform: scaleY(1);
        }

        .btn-transcribe {
            background: linear-gradient(135deg, var(--accent), var(--accent2));
            color: var(--bg);
            font-size: 1em;
            font-weight: 700;
            padding: 12px 35px;
            border: none;
            border-radius: 30px;
            letter-spacing: 2px;
            cursor: pointer;
            box-shadow: 0 6px 25px rgba(79,209,197,0.3);
            transition: all 0.3s;
        }

        .btn-transcribe:hover { transform: translateY(-2px); }
        .btn-transcribe:disabled { opacity: 0.6; cursor: not-allowed; }

        .gt-box {
            background: rgba(79,209,197,0.08);
            border: 2px solid rgba(79,209,197,0.4);
            border-radius: 14px;
            padding: 18px 28px;
            text-align: center;
            font-size: 1.25em;
            font-weight: 500;
            margin-bottom: 22px;
            width: 100%;
            color: var(--text);
            letter-spacing: 0.5px;
        }

        .gt-box::before {
            content: "GROUND TRUTH";
            display: block;
            font-size: 0.6em;
            color: var(--accent);
            letter-spacing: 2px;
            margin-bottom: 8px;
            font-weight: 700;
        }

        .results-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            width: 100%;
            margin-bottom: 20px;
        }

        .result-card {
            background: rgba(255,255,255,0.03);
            border-radius: 16px;
            overflow: hidden;
            border: 2px solid transparent;
        }

        .result-card.base { border-color: rgba(245,101,101,0.4); }
        .result-card.sawtak { border-color: rgba(79,209,197,0.4); }

        .result-top {
            padding: 12px 18px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .result-card.base .result-top { background: rgba(245,101,101,0.15); }
        .result-card.sawtak .result-top { background: rgba(79,209,197,0.15); }

        .badge {
            font-weight: 700;
            font-size: 0.8em;
            letter-spacing: 1px;
            padding: 6px 14px;
            border-radius: 15px;
            text-transform: uppercase;
        }

        .badge.base {
            background: linear-gradient(135deg, #e53e3e, #c53030);
            color: white;
            box-shadow: 0 2px 8px rgba(229,62,62,0.3);
        }
        .badge.sawtak {
            background: linear-gradient(135deg, var(--accent), var(--accent2));
            color: var(--bg);
            box-shadow: 0 2px 8px rgba(79,209,197,0.3);
        }

        .wer {
            font-size: 0.85em;
            font-weight: 700;
            padding: 5px 12px;
            border-radius: 10px;
        }

        .wer.base {
            background: rgba(229,62,62,0.2);
            color: #fc8181;
            border: 1px solid rgba(229,62,62,0.3);
        }
        .wer.sawtak {
            background: rgba(79,209,197,0.2);
            color: #4fd1c5;
            border: 1px solid rgba(79,209,197,0.3);
        }

        .result-body {
            padding: 20px;
            font-size: 1.15em;
            line-height: 1.8;
            min-height: 70px;
            background: rgba(0,0,0,0.15);
            color: var(--text);
        }

        .result-body .error {
            background: rgba(245,101,101,0.25);
            color: #fc8181;
            padding: 3px 8px;
            border-radius: 4px;
            text-decoration: line-through;
            text-decoration-color: rgba(245,101,101,0.6);
        }
        .result-body .missing {
            color: #fc8181;
            font-style: italic;
            opacity: 0.7;
            font-size: 0.9em;
        }
        .result-body .correct {
            background: rgba(72,187,120,0.25);
            color: #68d391;
            padding: 3px 8px;
            border-radius: 4px;
            font-weight: 500;
        }
        .result-body .warn {
            background: rgba(236,201,75,0.2);
            color: #f6e05e;
            padding: 3px 8px;
            border-radius: 4px;
        }
        .result-body .missing-s {
            color: #f6e05e;
            font-style: italic;
            opacity: 0.7;
            font-size: 0.9em;
        }

        .verdict {
            width: 100%;
            padding: 18px;
            border-radius: 14px;
            text-align: center;
            font-size: 1.2em;
            font-weight: 700;
            letter-spacing: 2px;
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            color: var(--dim);
        }

        .verdict.perfect { background: linear-gradient(135deg, #276749, #48bb78); color: white; border: none; }
        .verdict.better { background: linear-gradient(135deg, var(--accent2), var(--accent)); color: var(--bg); border: none; }

        /* Loading */
        .loading { display: none; }
        .loading.active { display: inline-block; }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .spinner {
            width: 20px;
            height: 20px;
            border: 2px solid var(--bg);
            border-top-color: transparent;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
            display: inline-block;
            margin-right: 8px;
            vertical-align: middle;
        }

        /* Audio */
        audio {
            width: 100%;
            margin-bottom: 15px;
            border-radius: 10px;
        }

        /* Enrollment Choice Cards */
        .choice-container {
            display: flex;
            gap: 30px;
            margin: 30px 0;
            width: 100%;
            justify-content: center;
        }

        .choice-card {
            background: rgba(255,255,255,0.03);
            border: 2px solid rgba(255,255,255,0.15);
            border-radius: 20px;
            padding: 30px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s;
            flex: 1;
            max-width: 280px;
        }

        .choice-card:hover {
            background: rgba(79,209,197,0.1);
            border-color: var(--accent);
            transform: translateY(-5px);
        }

        .choice-icon {
            font-size: 3em;
            margin-bottom: 15px;
        }

        .choice-title {
            font-size: 1.2em;
            font-weight: 600;
            color: var(--text);
            margin-bottom: 10px;
        }

        .choice-desc {
            color: var(--dim);
            font-size: 0.9em;
            line-height: 1.5;
        }

        .choice-badge {
            display: inline-block;
            background: var(--accent);
            color: var(--bg);
            font-size: 0.75em;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 20px;
            margin-top: 15px;
        }

        /* Demo speaker info (shown after choice) */
        .demo-info {
            display: none;
            animation: fadeIn 0.5s ease;
        }

        .demo-info.visible {
            display: block;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .choice-container.hidden {
            display: none;
        }
    </style>
</head>
<body>
        <!-- PAGE 1: LANDING -->
        <div class="page landing active" id="page0">
            <img src="data:image/png;base64,{{ logo }}" class="logo" alt="SAWTAK">
            <p class="tagline">Your Voice, Understood</p>
            <div class="stats">
                <div class="stat"><span class="stat-num">~80%</span><span class="stat-lbl">More Accurate</span></div>
                <div class="stat"><span class="stat-num">10 min</span><span class="stat-lbl">Enrollment</span></div>
                <div class="stat"><span class="stat-num">13.1%</span><span class="stat-lbl">Sentence WER</span></div>
            </div>
            <button class="btn" onclick="goToPage(1)">START DEMO</button>
        </div>

        <!-- PAGE 2: ENROLLMENT -->
        <div class="page enrollment" id="page1">
            <div class="inner">
            <div class="page-header">
                <img src="data:image/png;base64,{{ logo }}">
                <span>SAWTAK</span>
            </div>

            <h2 style="color: var(--text); margin-bottom: 10px; font-size: 1.5em;">Speaker Enrollment</h2>
            <p style="color: var(--dim); margin-bottom: 25px; text-align: center;">Choose how to personalize the speech recognition model</p>

            <!-- Choice Cards -->
            <div class="choice-container" id="choiceContainer">
                <div class="choice-card" onclick="selectRecord()">
                    <div class="choice-icon">🎤</div>
                    <div class="choice-title">Record Your Voice</div>
                    <div class="choice-desc">Record 30 sentences to train a personalized model for your unique voice</div>
                    <div class="choice-badge">~10 minutes</div>
                </div>
                <div class="choice-card" onclick="selectDemo()">
                    <div class="choice-icon">👤</div>
                    <div class="choice-title">Use Demo Speaker</div>
                    <div class="choice-desc">Use our pre-enrolled speaker to see how SAWTAK performs</div>
                    <div class="choice-badge">INSTANT</div>
                </div>
            </div>

            <!-- Demo Speaker Info (shown after selecting either option) -->
            <div class="demo-info" id="demoInfo">
                <div class="card">
                    <div class="speaker-box">
                        <div class="speaker-name">Speaker M05</div>
                        <div class="speaker-info">TORGO Database - Dysarthric Speech</div>
                        <div class="info-grid">
                            <div class="info-item"><span class="info-num">150</span><span class="info-lbl">Train Samples</span></div>
                            <div class="info-item"><span class="info-num">10 min</span><span class="info-lbl">Audio Data</span></div>
                            <div class="info-item"><span class="info-num">26</span><span class="info-lbl">Test Sentences</span></div>
                        </div>
                    </div>
                    <p id="demoMessage" style="color: var(--dim); text-align: center; font-size: 0.95em; margin-top: 15px;"></p>
                </div>
                <div class="btn-row">
                    <button class="btn-secondary" onclick="resetChoice()">BACK</button>
                    <button class="btn-next" onclick="goToPage(2)">TEST MODEL</button>
                </div>
            </div>

            <!-- Back button (only when choices visible) -->
            <div class="btn-row" id="choiceBackBtn">
                <button class="btn-secondary" onclick="goToPage(0)">BACK</button>
            </div>
            </div>
        </div>

        <!-- PAGE 3: TEST -->
        <div class="page test-page" id="page2">
            <div class="inner">
            <div class="test-header">
                <div class="page-header" style="margin:0;">
                    <img src="data:image/png;base64,{{ logo }}">
                    <span>SAWTAK</span>
                </div>
                <button class="btn-secondary" onclick="goToPage(1)">BACK</button>
            </div>

            <div class="input-row">
                <div class="custom-dropdown" id="customDropdown">
                    <div class="dropdown-selected" onclick="toggleDropdown()">
                        <span id="selectedText">{{ samples[0] }}</span>
                        <span class="dropdown-arrow"></span>
                    </div>
                    <div class="dropdown-options" id="dropdownOptions">
                        {% for sample in samples %}
                        <div class="dropdown-option{% if loop.first %} selected{% endif %}" data-value="{{ sample }}" onclick="selectOption(this)">{{ sample }}</div>
                        {% endfor %}
                    </div>
                </div>
                <input type="hidden" id="sampleSelect" value="{{ samples[0] }}">
                <button class="btn-transcribe" id="transcribeBtn" onclick="transcribe()">
                    <span class="loading" id="loadingSpinner"><span class="spinner"></span></span>
                    TRANSCRIBE
                </button>
            </div>

            <audio id="audioPlayer" controls style="display:none;"></audio>

            <div class="gt-box" id="gtBox">Select a sample and click TRANSCRIBE</div>

            <div class="results-row">
                <div class="result-card base">
                    <div class="result-top">
                        <span class="badge base">Generic Model</span>
                        <span class="wer base" id="baseWer"></span>
                    </div>
                    <div class="result-body" id="baseResult">—</div>
                </div>
                <div class="result-card sawtak">
                    <div class="result-top">
                        <span class="badge sawtak">SAWTAK</span>
                        <span class="wer sawtak" id="sawtakWer"></span>
                    </div>
                    <div class="result-body" id="sawtakResult">—</div>
                </div>
            </div>

            <div class="verdict" id="verdict">Results will appear here</div>
            </div>
        </div>

    <script>
        let currentPage = 0;
        let dropdownOpen = false;

        function toggleDropdown() {
            const selected = document.querySelector('.dropdown-selected');
            const options = document.getElementById('dropdownOptions');
            dropdownOpen = !dropdownOpen;

            if (dropdownOpen) {
                selected.classList.add('open');
                options.classList.add('open');
            } else {
                selected.classList.remove('open');
                options.classList.remove('open');
            }
        }

        function selectOption(element) {
            const value = element.dataset.value;
            document.getElementById('sampleSelect').value = value;
            document.getElementById('selectedText').textContent = value;

            // Update selected state
            document.querySelectorAll('.dropdown-option').forEach(opt => opt.classList.remove('selected'));
            element.classList.add('selected');

            // Close dropdown
            toggleDropdown();
        }

        // Close dropdown when clicking outside
        document.addEventListener('click', function(e) {
            const dropdown = document.getElementById('customDropdown');
            if (dropdown && !dropdown.contains(e.target) && dropdownOpen) {
                toggleDropdown();
            }
        });

        function selectRecord() {
            document.getElementById('choiceContainer').classList.add('hidden');
            document.getElementById('choiceBackBtn').style.display = 'none';
            document.getElementById('demoInfo').classList.add('visible');
            document.getElementById('demoMessage').innerHTML =
                "<strong>For this demo</strong>, we will use our pre-enrolled speaker.<br>" +
                "In the full product, your voice would be recorded and trained here.";
        }

        function selectDemo() {
            document.getElementById('choiceContainer').classList.add('hidden');
            document.getElementById('choiceBackBtn').style.display = 'none';
            document.getElementById('demoInfo').classList.add('visible');
            document.getElementById('demoMessage').innerHTML =
                'Model fine-tuned using only <strong>10 minutes</strong> of enrollment data.';
        }

        function resetChoice() {
            document.getElementById('choiceContainer').classList.remove('hidden');
            document.getElementById('choiceBackBtn').style.display = 'flex';
            document.getElementById('demoInfo').classList.remove('visible');
        }

        function goToPage(page) {
            if (page === currentPage) return;

            // Reset enrollment choice when leaving page 1
            if (currentPage === 1) {
                resetChoice();
            }

            const oldPage = document.getElementById('page' + currentPage);
            const newPage = document.getElementById('page' + page);

            // Determine direction
            if (page > currentPage) {
                // Going forward: old page exits left, new page enters from right
                oldPage.classList.remove('active');
                oldPage.classList.add('exit-left');
                newPage.classList.remove('exit-left');
                newPage.classList.add('active');
            } else {
                // Going back: old page exits right (default), new page enters from left
                oldPage.classList.remove('active');
                newPage.classList.add('exit-left'); // Start from left
                // Small delay then bring it in
                setTimeout(() => {
                    newPage.classList.remove('exit-left');
                    newPage.classList.add('active');
                }, 50);
            }

            // Clean up old page after transition
            setTimeout(() => {
                if (page > currentPage) {
                    oldPage.classList.remove('exit-left');
                }
            }, 600);

            currentPage = page;
        }

        async function transcribe() {
            const sample = document.getElementById('sampleSelect').value;
            const btn = document.getElementById('transcribeBtn');
            const spinner = document.getElementById('loadingSpinner');

            btn.disabled = true;
            spinner.classList.add('active');

            try {
                const response = await fetch('/api/transcribe', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ sample: sample })
                });

                const data = await response.json();

                document.getElementById('gtBox').textContent = `"${data.ground_truth}"`;
                document.getElementById('baseResult').innerHTML = data.base_html;
                document.getElementById('sawtakResult').innerHTML = data.sawtak_html;
                document.getElementById('baseWer').textContent = data.base_wer + '% WER';
                document.getElementById('sawtakWer').textContent = data.sawtak_wer + '% WER';

                const verdict = document.getElementById('verdict');
                verdict.className = 'verdict ' + data.verdict_class;
                verdict.textContent = data.verdict_text;

                const audio = document.getElementById('audioPlayer');
                audio.src = '/' + data.audio_path;
                audio.style.display = 'block';

            } catch (err) {
                console.error(err);
            }

            btn.disabled = false;
            spinner.classList.remove('active');
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, logo=logo_base64, samples=SAMPLE_LIST)

@app.route('/', methods=['POST'])
@app.route('/transcribe', methods=['POST'])
@app.route('/api/transcribe', methods=['POST'])
def transcribe():
    data = request.json
    sample = data.get('sample')

    if sample not in PRECOMPUTED:
        return jsonify({'error': 'Invalid sample'})

    result = PRECOMPUTED[sample]
    return jsonify(result)

# Serve audio files locally (in production, Vercel serves from /public)
@app.route('/audio/<path:filename>')
def serve_audio(filename):
    from flask import send_from_directory
    audio_dir = BASE_DIR.parent / "public" / "audio"
    return send_from_directory(audio_dir, filename, mimetype='audio/wav')

if __name__ == '__main__':
    print("\n" + "="*60)
    print("SAWTAK Demo (Vercel Version) - Local Test")
    print("Open: http://127.0.0.1:8080")
    print("="*60 + "\n")
    app.run(host='127.0.0.1', port=8080, debug=False)
