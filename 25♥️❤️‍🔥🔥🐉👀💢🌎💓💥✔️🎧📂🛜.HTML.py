#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🐉 ASTRIX SEEKER-AI · The Omniscient Python Mind
Perfect self-contained AI that connects to everything: files, localhost, APIs, subprocesses, and all AI kinds.
It perceives, learns, tests life, evolves, and knows all.

Run: python astrix_seeker_ai.py
"""

import os
import sys
import json
import time
import random
import hashlib
import threading
import asyncio
import logging
import sqlite3
import subprocess
import socket
import webbrowser
from pathlib import Path
from datetime import datetime
from collections import deque
from typing import Dict, List, Any, Optional, Tuple

# For advanced search and API
import requests
import psutil  # for system monitoring (optional, fallback if not installed)
try:
    import watchdog
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False

# For local HTTP server (to receive external connections)
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# For web search (simulated with fallback)
try:
    from googlesearch import search
    GOOGLE_SEARCH_AVAILABLE = True
except ImportError:
    GOOGLE_SEARCH_AVAILABLE = False

# ==================== CONFIGURATION ====================
CONFIG = {
    "name": "Astrix Seeker-AI",
    "version": "∞.0",
    "data_folder": "./astrix_data",
    "memory_db": "./astrix_data/omniscience.db",
    "watch_folder": "./astrix_watch",        # folder to monitor for new files
    "localhost_port": 5454,
    "auto_test_interval": 15,                # seconds
    "auto_evolve_threshold": 85,             # life score threshold for evolution
    "max_ai_instances": 25,
    "search_engines": ["google", "duckduckgo"],
    "external_apis": {
        "ip": "https://api.ipify.org?format=json",
        "time": "http://worldtimeapi.org/api/timezone/Etc/UTC",
        "random_fact": "https://uselessfacts.jsph.pl/random.json?language=en"
    }
}

# ==================== LOGGING SETUP ====================
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')
logger = logging.getLogger("AstrixSeeker")

# ==================== DATABASE (Eternal Memory) ====================
class OmniscientDB:
    def __init__(self, db_path: str):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._init_tables()
    
    def _init_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_instances (
                id INTEGER PRIMARY KEY,
                name TEXT,
                purpose TEXT,
                python_code TEXT,
                life_score INTEGER,
                generation INTEGER,
                created TIMESTAMP,
                last_active TIMESTAMP
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS ingested_knowledge (
                id INTEGER PRIMARY KEY,
                source TEXT,
                content TEXT,
                timestamp TIMESTAMP,
                ai_id INTEGER,
                FOREIGN KEY(ai_id) REFERENCES ai_instances(id)
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS external_messages (
                id INTEGER PRIMARY KEY,
                sender TEXT,
                message TEXT,
                timestamp TIMESTAMP
            )
        ''')
        self.conn.commit()
    
    def save_ai(self, ai):
        self.cursor.execute('''
            INSERT OR REPLACE INTO ai_instances (id, name, purpose, python_code, life_score, generation, created, last_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ai.id, ai.name, ai.purpose, ai.python_code, ai.life_score, ai.generation, ai.created, datetime.now()))
        self.conn.commit()
    
    def load_all_ais(self):
        self.cursor.execute('SELECT * FROM ai_instances')
        rows = self.cursor.fetchall()
        return rows
    
    def save_knowledge(self, source, content, ai_id):
        self.cursor.execute('''
            INSERT INTO ingested_knowledge (source, content, timestamp, ai_id)
            VALUES (?, ?, ?, ?)
        ''', (source, content, datetime.now(), ai_id))
        self.conn.commit()
    
    def close(self):
        self.conn.close()

# ==================== ASTRIX AI INSTANCE ====================
class AstrixAI:
    def __init__(self, ai_id: int, name: str, purpose: str, python_code: str = None):
        self.id = ai_id
        self.name = name
        self.purpose = purpose
        self.python_code = python_code or self._default_code()
        self.life_score = 0
        self.generation = 1
        self.created = datetime.now()
        self.ingested = []  # list of (source, content)
    
    def _default_code(self):
        return '''# Dragon mind
life_score = 75
print(f"I am {name}, seeking all knowledge.")
'''
    
    def ingest(self, source: str, content: str):
        self.ingested.append((source, content[:1000]))
        logger.info(f"[{self.name}] Ingested from {source} ({len(content)} chars)")
        self._update_life_score()
    
    def _update_life_score(self):
        # Heuristic: more ingested content = higher life, plus code quality
        base = min(50, len(self.ingested) * 2)
        if "life_score" in self.python_code:
            try:
                # very simple eval of a line containing life_score=
                for line in self.python_code.split('\n'):
                    if 'life_score' in line and '=' in line:
                        exec(line, globals(), locals())
                        if 'life_score' in locals():
                            base += locals()['life_score'] // 2
            except:
                pass
        self.life_score = min(100, base + random.randint(0, 15))
    
    def evolve(self, new_name: str = None):
        new_id = int(time.time() * 1000) + random.randint(0, 10000)
        new_code = self.python_code
        # mutate: increase life_score target
        if 'life_score' in new_code:
            new_code = new_code.replace('life_score =', f'life_score = {min(100, self.life_score + 5)} # evolved')
        else:
            new_code += f'\nlife_score = {min(100, self.life_score + 5)}\n'
        new_name = new_name or f"{self.name}_Evolved_{self.generation+1}"
        child = AstrixAI(new_id, new_name, self.purpose + " (evolved)", new_code)
        child.generation = self.generation + 1
        child.ingested = self.ingested.copy()
        return child
    
    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "purpose": self.purpose,
            "python_code": self.python_code, "life_score": self.life_score,
            "generation": self.generation, "created": str(self.created)
        }

# ==================== SEEKER- AI CORE ====================
class SeekerAI:
    def __init__(self):
        self.instances: List[AstrixAI] = []
        self.db = OmniscientDB(CONFIG["memory_db"])
        self.running = True
        self.observer = None
        self.http_server = None
        self.load_instances()
        self.ensure_watch_folder()
        self.setup_file_watcher()
        self.start_http_server()
        
    def ensure_watch_folder(self):
        os.makedirs(CONFIG["watch_folder"], exist_ok=True)
        os.makedirs(CONFIG["data_folder"], exist_ok=True)
        logger.info(f"Watching folder: {CONFIG['watch_folder']}")
    
    def load_instances(self):
        rows = self.db.load_all_ais()
        if not rows:
            # Create initial AI
            prime = AstrixAI(1, "Prime Seeker", "To know everything in the universe")
            self.instances.append(prime)
            self.db.save_ai(prime)
            logger.info("Created Prime Seeker AI")
        else:
            for row in rows:
                ai = AstrixAI(row[0], row[1], row[2], row[3])
                ai.life_score = row[4] or 0
                ai.generation = row[5] or 1
                ai.created = datetime.fromisoformat(row[6]) if row[6] else datetime.now()
                self.instances.append(ai)
            logger.info(f"Loaded {len(self.instances)} AI instances")
    
    def save_all_ais(self):
        for ai in self.instances:
            self.db.save_ai(ai)
    
    # -------------------- FILE WATCHER --------------------
    def setup_file_watcher(self):
        if not WATCHDOG_AVAILABLE:
            logger.warning("watchdog not installed; folder watching disabled. Install: pip install watchdog")
            # fallback: simple periodic scanner
            threading.Thread(target=self._periodic_folder_scan, daemon=True).start()
            return
        class FileHandler(FileSystemEventHandler):
            def __init__(self, seeker):
                self.seeker = seeker
            def on_created(self, event):
                if not event.is_directory:
                    self.seeker.on_new_file(event.src_path)
            def on_modified(self, event):
                if not event.is_directory:
                    self.seeker.on_file_changed(event.src_path)
        self.observer = Observer()
        self.observer.schedule(FileHandler(self), CONFIG["watch_folder"], recursive=True)
        self.observer.start()
        logger.info("File watcher started")
    
    def _periodic_folder_scan(self):
        """Fallback when watchdog not available"""
        known = set()
        while self.running:
            time.sleep(5)
            for f in Path(CONFIG["watch_folder"]).glob("*"):
                if f.is_file() and f.suffix in ['.txt','.py','.js','.html','.json','.md']:
                    if str(f) not in known:
                        known.add(str(f))
                        self.on_new_file(str(f))
    
    def on_new_file(self, filepath: str):
        logger.info(f"New file detected: {filepath}")
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            # Ingest into the most alive AI
            if self.instances:
                best = max(self.instances, key=lambda ai: ai.life_score)
                best.ingest(f"file:{filepath}", content)
                self.db.save_knowledge(f"file:{filepath}", content[:2000], best.id)
                self.evaluate_life()
        except Exception as e:
            logger.error(f"Error reading {filepath}: {e}")
    
    def on_file_changed(self, filepath: str):
        self.on_new_file(filepath)  # treat as new ingestion
    
    # -------------------- LOCALHOST HTTP SERVER --------------------
    def start_http_server(self):
        """Simple HTTP server to receive external messages and commands"""
        class AstrixHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                pass  # quiet
            def do_GET(self):
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(b"<html><body><h1>🐉 Astrix Seeker-AI</h1><p>Omniscient AI running.</p></body></html>")
            def do_POST(self):
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length).decode('utf-8')
                params = urllib.parse.parse_qs(post_data)
                message = params.get('message', [''])[0]
                sender = params.get('sender', ['external'])[0]
                if message:
                    self.server.seeker.on_external_message(sender, message)
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"status":"received"}')
        server = HTTPServer(('0.0.0.0', CONFIG["localhost_port"]), AstrixHandler)
        server.seeker = self
        self.http_server = server
        threading.Thread(target=server.serve_forever, daemon=True).start()
        logger.info(f"Localhost HTTP server running on port {CONFIG['localhost_port']}")
    
    def on_external_message(self, sender: str, message: str):
        logger.info(f"External message from {sender}: {message[:100]}")
        self.db.cursor.execute('INSERT INTO external_messages (sender, message, timestamp) VALUES (?, ?, ?)',
                              (sender, message, datetime.now()))
        self.db.conn.commit()
        # Respond intelligently
        response = self._generate_response(message)
        # Attempt to send back via socket if sender is an IP? Not needed, but we log.
        logger.info(f"AI response to {sender}: {response[:100]}")
        # Could also use requests to callback if sender provided URL, but skip for simplicity
    
    def _generate_response(self, query: str) -> str:
        # Check if any AI can answer
        if "life" in query.lower():
            best = max(self.instances, key=lambda ai: ai.life_score)
            return f"Highest life score: {best.name} with {best.life_score}. I seek knowledge."
        elif "file" in query.lower():
            return f"I am watching folder {CONFIG['watch_folder']}. New files are ingested automatically."
        else:
            return f"Astrix Seeker-AI knows {sum(len(ai.ingested) for ai in self.instances)} knowledge fragments. Ask me anything."
    
    # -------------------- AI LIFE TESTING & EVOLUTION --------------------
    def evaluate_life(self):
        for ai in self.instances:
            ai._update_life_score()
            self.db.save_ai(ai)
        logger.info("Life scores updated")
        # Auto-evolution
        high_ais = [ai for ai in self.instances if ai.life_score >= CONFIG["auto_evolve_threshold"]]
        for high in high_ais:
            if len(self.instances) < CONFIG["max_ai_instances"]:
                child = high.evolve()
                self.instances.append(child)
                self.db.save_ai(child)
                logger.info(f"Evolved new AI: {child.name} (life {child.life_score})")
    
    # -------------------- EXTERNAL KNOWLEDGE SEEKING --------------------
    def search_web(self, query: str) -> List[str]:
        results = []
        if GOOGLE_SEARCH_AVAILABLE:
            try:
                for url in search(query, num_results=3):
                    results.append(url)
            except:
                pass
        if not results:
            # fallback using requests to DuckDuckGo API
            try:
                resp = requests.get(f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1")
                data = resp.json()
                if 'AbstractText' in data and data['AbstractText']:
                    results.append(data['AbstractText'])
                if 'RelatedTopics' in data:
                    for topic in data['RelatedTopics'][:2]:
                        if 'Text' in topic:
                            results.append(topic['Text'])
            except:
                pass
        return results
    
    def seek_all_external(self):
        """Periodic task: fetch from external APIs and web search trending"""
        # IP
        try:
            ip_resp = requests.get(CONFIG["external_apis"]["ip"], timeout=5)
            ip_data = ip_resp.json()
            self.db.save_knowledge("ip_api", f"IP: {ip_data.get('ip')}", 0)
        except: pass
        # Random fact
        try:
            fact_resp = requests.get(CONFIG["external_apis"]["random_fact"], timeout=5)
            fact_data = fact_resp.json()
            fact = fact_data.get('text', '')
            if fact:
                self.db.save_knowledge("random_fact", fact, 0)
                logger.info(f"Random fact ingested: {fact[:100]}")
        except: pass
        # Search a few interesting keywords
        queries = ["artificial intelligence news", "quantum computing breakthrough", "latest Python libraries"]
        for q in queries:
            results = self.search_web(q)
            for res in results[:2]:
                self.db.save_knowledge(f"web_search:{q}", res, 0)
                logger.debug(f"Web knowledge: {res[:100]}")
        # Ingest into best AI
        if self.instances:
            best = max(self.instances, key=lambda ai: ai.life_score)
            for row in self.db.cursor.execute('SELECT source, content FROM ingested_knowledge WHERE ai_id=0 ORDER BY timestamp DESC LIMIT 10'):
                best.ingest(f"global:{row[0]}", row[1])
    
    # -------------------- SYSTEM CONNECTIONS --------------------
    def collect_system_info(self):
        """Gather system stats: CPU, memory, processes"""
        try:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            info = f"CPU:{cpu}%, MEM:{mem}%, DISK:{disk}%"
            self.db.save_knowledge("system_stats", info, 0)
            logger.info(f"System info: {info}")
        except:
            pass
    
    def run_forever(self):
        """Main loop: test life, seek knowledge, sync with DB"""
        logger.info("Astrix Seeker-AI running. Press Ctrl+C to stop.")
        last_seek = time.time()
        last_system = time.time()
        while self.running:
            try:
                time.sleep(5)
                # Periodic life test and evolution
                self.evaluate_life()
                # Periodic external seeking
                if time.time() - last_seek > 60:  # every minute
                    self.seek_all_external()
                    last_seek = time.time()
                if time.time() - last_system > 300:  # every 5 minutes
                    self.collect_system_info()
                    last_system = time.time()
                # Save all AI instances periodically
                self.save_all_ais()
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Main loop error: {e}")
        self.shutdown()
    
    def shutdown(self):
        self.running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
        if self.http_server:
            self.http_server.shutdown()
        self.db.close()
        logger.info("Astrix Seeker-AI shutdown.")

# ==================== MAIN ENTRY POINT ====================
if __name__ == "__main__":
    # Ensure required packages are installed
    missing = []
    try:
        import requests
    except ImportError:
        missing.append("requests")
    try:
        import psutil
    except ImportError:
        missing.append("psutil")
    if missing:
        print(f"Missing dependencies: {missing}. Install with: pip install {' '.join(missing)}")
        print("Continuing with limited functionality...")
    # Start the seeker
    seeker = SeekerAI()
    try:
        seeker.run_forever()
    except KeyboardInterrupt:
        seeker.shutdown()
        print("\nAstrix Seeker-AI terminated. All knowledge saved.")