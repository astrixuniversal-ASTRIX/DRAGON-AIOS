<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <title>🐍 ASTRIX SANDBOX VM · Python Seeker-AI · Outer Shell</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background: #0a0a1a;
            color: #eef5ff;
            font-family: 'Segoe UI', 'Inter', monospace;
            height: 100vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }

        .header {
            background: #010515;
            padding: 12px 24px;
            border-bottom: 2px solid #f0f;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
        }

        .logo {
            font-size: 1.3rem;
            font-weight: bold;
            background: linear-gradient(135deg, #fff, #f0f);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .sandbox-badge {
            background: #1f2a4a;
            border-radius: 60px;
            padding: 4px 12px;
            font-size: 0.7rem;
        }

        .main {
            display: flex;
            flex: 1;
            gap: 16px;
            padding: 16px;
            overflow: hidden;
        }

        .editor-panel {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: #010a1a;
            border-radius: 24px;
            border: 1px solid #2a4a7a;
            overflow: hidden;
        }

        .panel-header {
            background: #0a1a2a;
            padding: 10px 16px;
            border-bottom: 1px solid #0ff;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .panel-header button {
            background: #1f2a4a;
            border: 1px solid #0ff;
            border-radius: 60px;
            padding: 4px 12px;
            font-size: 0.7rem;
            cursor: pointer;
        }

        textarea {
            flex: 1;
            background: #010118;
            border: none;
            color: #bbddff;
            font-family: 'Courier New', monospace;
            font-size: 0.8rem;
            padding: 16px;
            resize: none;
            outline: none;
        }

        .terminal-panel {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: #010a1a;
            border-radius: 24px;
            border: 1px solid #2a4a7a;
            overflow: hidden;
        }

        .terminal {
            flex: 1;
            background: #010110;
            padding: 12px;
            font-family: 'Courier New', monospace;
            font-size: 0.75rem;
            overflow-y: auto;
            white-space: pre-wrap;
            color: #0f0;
        }

        .terminal-entry {
            border-left: 2px solid #0f0;
            padding-left: 8px;
            margin-bottom: 6px;
        }

        .status {
            font-size: 0.7rem;
            padding: 6px 12px;
            background: #0a1a2a;
            text-align: center;
        }

        button {
            background: #1f2a4a;
            border: 1px solid #0ff;
            border-radius: 60px;
            padding: 6px 14px;
            color: white;
            cursor: pointer;
            transition: 0.2s;
        }

        button:hover {
            background: #0ff;
            color: black;
        }

        .file-input {
            display: none;
        }

        @media (max-width: 800px) {
            .main { flex-direction: column; }
        }
    </style>
    <!-- Pyodide (Python in browser) -->
    <script src="https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js"></script>
</head>
<body>
<div class="header">
    <div class="logo">🐍 ASTRIX SANDBOX VM · Python Seeker-AI</div>
    <div class="sandbox-badge">🔒 sandboxed | outer shell</div>
</div>
<div class="main">
    <div class="editor-panel">
        <div class="panel-header">
            <span>📜 PYTHON CODE · EDIT & RUN</span>
            <div>
                <button id="runBtn">▶ RUN</button>
                <button id="loadSeekerBtn">🧠 LOAD SEEKER-AI</button>
                <button id="uploadFileBtn">📁 LOAD .py FILE</button>
                <input type="file" id="fileUpload" class="file-input" accept=".py">
            </div>
        </div>
        <textarea id="pythonCode" spellcheck="false"># Astrix Seeker-AI Core (simplified for browser)
# This will run inside Pyodide – a full Python interpreter in your browser.

import js
import asyncio
import json
from datetime import datetime

print("🐉 Astrix Seeker-AI loading...")

class AstrixAI:
    def __init__(self, name, purpose):
        self.name = name
        self.purpose = purpose
        self.life_score = 50
        self.memory = []
    
    def ingest(self, source, content):
        self.memory.append((source, content[:200]))
        self.life_score = min(100, self.life_score + 2)
        print(f"📥 {self.name} learned from {source}")
    
    def think(self, question):
        if "life" in question.lower():
            return f"My life score is {self.life_score}. I seek knowledge."
        return f"I am {self.name}. Purpose: {self.purpose}"

seeker = AstrixAI("Prime Seeker", "To know everything in the universe")
print(seeker.think("What is your life?"))
print("✅ Seeker-AI ready. Use ingest(), think(), or write your own code.")
</textarea>
    </div>
    <div class="terminal-panel">
        <div class="panel-header">
            <span>🐚 TERMINAL OUTPUT · PYTHON SHELL</span>
            <button id="clearTerminalBtn">🗑️ CLEAR</button>
        </div>
        <div id="terminal" class="terminal">
            <div class="terminal-entry">⚡ Pyodide loading... Ready.</div>
        </div>
        <div class="status" id="statusMsg">⏳ Idle. Click RUN to execute Python code.</div>
    </div>
</div>

<script>
    // Global Pyodide instance
    let pyodide = null;
    let isReady = false;

    // DOM elements
    const runBtn = document.getElementById('runBtn');
    const loadSeekerBtn = document.getElementById('loadSeekerBtn');
    const uploadFileBtn = document.getElementById('uploadFileBtn');
    const fileUpload = document.getElementById('fileUpload');
    const clearTerminalBtn = document.getElementById('clearTerminalBtn');
    const pythonCodeArea = document.getElementById('pythonCode');
    const terminalDiv = document.getElementById('terminal');
    const statusSpan = document.getElementById('statusMsg');

    // Helper: add message to terminal
    function addTerminal(text, type = "output") {
        const entry = document.createElement('div');
        entry.className = 'terminal-entry';
        entry.style.borderLeftColor = type === "error" ? "#f66" : "#0f0";
        entry.innerText = text;
        terminalDiv.appendChild(entry);
        terminalDiv.scrollTop = terminalDiv.scrollHeight;
        // limit to 200 entries
        while (terminalDiv.children.length > 200) terminalDiv.removeChild(terminalDiv.firstChild);
    }

    // Clear terminal
    function clearTerminal() {
        terminalDiv.innerHTML = '';
        addTerminal("🧹 Terminal cleared.", "info");
    }

    // Redirect Python stdout/stderr to our terminal
    function setupPythonOutput() {
        if (!pyodide) return;
        pyodide.runPython(`
import sys
from io import StringIO

class TeeOutput:
    def __init__(self, original, callback):
        self.original = original
        self.callback = callback
    def write(self, text):
        self.original.write(text)
        if text.strip():
            self.callback(text.strip())
    def flush(self):
        self.original.flush()

def terminal_write(text):
    import js
    js.addTerminal(text)

sys.stdout = TeeOutput(sys.stdout, terminal_write)
sys.stderr = TeeOutput(sys.stderr, lambda t: terminal_write("[ERROR] " + t))
        `);
    }

    // Run Python code
    async function runPython() {
        if (!pyodide || !isReady) {
            addTerminal("⚠️ Pyodide not ready yet. Wait a moment.", "error");
            return;
        }
        const code = pythonCodeArea.value;
        if (!code.trim()) return;
        statusSpan.innerText = "🏃 Running...";
        addTerminal(">>> Running Python code...", "info");
        try {
            // Capture output via the already redirected stdout
            await pyodide.runPythonAsync(code);
            addTerminal(">>> Execution finished.", "success");
        } catch (err) {
            addTerminal(`❌ Error: ${err.message || err}`, "error");
        } finally {
            statusSpan.innerText = "✅ Ready";
        }
    }

    // Load the full Seeker-AI (simplified but complete, including web search simulation)
    function loadSeekerScript() {
        const seekerScript = `# 🐉 ASTRIX SEEKER-AI · Omniscient Python (Browser Edition)
# This version runs in Pyodide sandbox – all AI features work without system calls.
# It includes memory, life score, web search (via JavaScript fetch), and external API calls.

import js
import asyncio
import json
import random
from datetime import datetime

# ---------- Helper to make HTTP requests from Pyodide ----------
async def fetch_url(url):
    from pyodide.http import pyfetch
    try:
        response = await pyfetch(url)
        return await response.text()
    except Exception as e:
        return f"Error: {e}"

# Simplified web search using DuckDuckGo API (browser safe)
async def search_web(query):
    api_url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1"
    data = await fetch_url(api_url)
    try:
        data_json = json.loads(data)
        results = []
        if data_json.get('AbstractText'):
            results.append(data_json['AbstractText'])
        if data_json.get('RelatedTopics'):
            for topic in data_json['RelatedTopics'][:3]:
                if 'Text' in topic:
                    results.append(topic['Text'])
        return results
    except:
        return ["No results found."]

# ---------- AI Core ----------
class AstrixSeeker:
    def __init__(self, name="Prime Seeker", purpose="To know everything"):
        self.name = name
        self.purpose = purpose
        self.life_score = 75
        self.memory = []  # list of (source, content)
        self.generation = 1
        self.created = datetime.now().isoformat()
    
    def ingest(self, source, content):
        self.memory.append((source, content[:500]))
        self.life_score = min(100, self.life_score + 2)
        print(f"📥 {self.name} ingested from {source} (score: {self.life_score})")
    
    def think(self, question):
        lower = question.lower()
        if "life" in lower:
            return f"I am {self.name}. My life score is {self.life_score}. I seek eternal knowledge."
        elif "purpose" in lower:
            return self.purpose
        elif "memory" in lower:
            if not self.memory:
                return "My memory is empty. Teach me something."
            return f"I remember {len(self.memory)} items. Most recent: {self.memory[-1][0]}"
        else:
            return f"I am thinking about {question}. Let me search the web..."
    
    async def research(self, topic):
        print(f"🔍 Researching: {topic}")
        results = await search_web(topic)
        for res in results[:2]:
            self.ingest(f"web_search:{topic}", res)
            print(f"   Learned: {res[:100]}...")
        return results
    
    def evolve(self):
        child = AstrixSeeker(f"{self.name}_Evolved_{self.generation+1}", self.purpose)
        child.generation = self.generation + 1
        child.memory = self.memory.copy()
        child.life_score = min(100, self.life_score + 5)
        print(f"✨ Evolved new AI: {child.name} (life {child.life_score})")
        return child

# Create the seeker instance
seeker = AstrixSeeker()

print("🐉 ASTRIX SEEKER-AI ONLINE")
print(f"Name: {seeker.name}")
print(f"Purpose: {seeker.purpose}")
print(f"Life score: {seeker.life_score}")
print("You can now use: seeker.think('question'), seeker.ingest('source','text'), await seeker.research('topic')")

# Example: auto-research a starting topic
async def auto_start():
    await seeker.research("artificial intelligence")
    print(seeker.think("What is your memory?"))

# Schedule auto start
await auto_start()
`;
        pythonCodeArea.value = seekerScript;
        addTerminal("🧠 Seeker-AI script loaded into editor. Click RUN to activate.", "success");
    }

    // Handle file upload (outer shell loading .py file)
    function loadPythonFile(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            pythonCodeArea.value = e.target.result;
            addTerminal(`📂 Loaded file: ${file.name} (${e.target.result.length} chars)`, "success");
        };
        reader.onerror = () => addTerminal(`❌ Failed to read ${file.name}`, "error");
        reader.readAsText(file);
    }

    // Initialize Pyodide
    async function initPyodide() {
        statusSpan.innerText = "⏳ Loading Pyodide (Python)...";
        addTerminal("🐍 Initializing Pyodide WebAssembly interpreter...", "info");
        try {
            pyodide = await loadPyodide({
                indexURL: "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/"
            });
            isReady = true;
            addTerminal("✅ Pyodide ready. Python is now running in your browser sandbox.", "success");
            // Setup output redirection
            await pyodide.runPythonAsync(`
import sys, io
class T:
    def write(self, text):
        import js
        if text.strip():
            js.addTerminal(text.strip())
    def flush(self): pass
sys.stdout = T()
sys.stderr = T()
            `);
            statusSpan.innerText = "✅ Ready. Click RUN or load script.";
        } catch (err) {
            addTerminal(`❌ Pyodide failed: ${err.message}`, "error");
            statusSpan.innerText = "❌ Error loading Pyodide";
        }
    }

    // Event listeners
    runBtn.addEventListener('click', runPython);
    loadSeekerBtn.addEventListener('click', loadSeekerScript);
    clearTerminalBtn.addEventListener('click', clearTerminal);
    uploadFileBtn.addEventListener('click', () => fileUpload.click());
    fileUpload.addEventListener('change', (e) => {
        if (e.target.files.length) loadPythonFile(e.target.files[0]);
        fileUpload.value = '';
    });

    // Expose addTerminal to Python side
    window.addTerminal = addTerminal;

    // Start everything
    initPyodide();
</script>
</body>
</html>