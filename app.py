#!/usr/bin/env python3
import json
import paramiko
import socket
import threading
import time
from flask import Flask, render_template, jsonify
from datetime import datetime
from zoneinfo import ZoneInfo  # Python 3.9+
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Global state to store check results
check_results = {}
last_check_time = None
# Define Eastern Time Zone
EASTERN_TZ = ZoneInfo("America/New_York")

def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Error loading config: {e}")
        return {"users": [], "machines": []}

def check_ssh_access(username, password, host, port=22, timeout=10):
    """
    Check if SSH access works with given credentials
    Returns: 'success' if login works, 'failed' if it doesn't, 'error' if connection issue
    """
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(
            hostname=host,
            port=port,
            username=username,
            password=password,
            timeout=timeout,
            look_for_keys=False,
            allow_agent=False,
            banner_timeout=timeout
        )
        client.close()
        return 'success'
    except paramiko.AuthenticationException:
        return 'failed'
    except paramiko.SSHException as e:
        logging.warning(f"SSH error for {username}@{host}: {e}")
        return 'error'
    except socket.timeout:
        logging.warning(f"Timeout connecting to {username}@{host}")
        return 'error'
    except socket.error as e:
        logging.warning(f"Network error for {username}@{host}: {e}")
        return 'error'
    except Exception as e:
        logging.warning(f"Connection error for {username}@{host}: {e}")
        return 'error'
    finally:
        try:
            client.close()
        except:
            pass

def run_checks():
    """Run SSH checks for all user/machine combinations"""
    global check_results, last_check_time
    
    config = load_config()
    users = config.get('users', [])
    machines = config.get('machines', [])
    
    logging.info(f"Running checks for {len(users)} users across {len(machines)} machines")
    
    new_results = {}
    
    for user in users:
        username = user['username']
        password = user['password']
        new_results[username] = {}
        
        for machine in machines:
            machine_name = machine['name']
            ip = machine['ip']
            
            status = check_ssh_access(username, password, ip)
            new_results[username][machine_name] = status
            logging.info(f"{username}@{machine_name} ({ip}): {status}")
    
    check_results = new_results
    # Set last check time to Eastern Time
    last_check_time = datetime.now(EASTERN_TZ)
    logging.info("Check cycle completed")

def background_checker(interval=60):
    """Background thread to periodically check SSH access"""
    while True:
        run_checks()
        time.sleep(interval)

@app.route('/health')
def health():
    """Health check endpoint"""
    # Use Eastern Time for health check timestamp
    return jsonify({'status': 'healthy', 'timestamp': datetime.now(EASTERN_TZ).isoformat()})

@app.route('/')
def index():
    """Render the main pwn board page"""
    config = load_config()
    return render_template('index.html', 
                         users=config.get('users', []),
                         machines=config.get('machines', []))

@app.route('/api/status')
def get_status():
    """API endpoint to get current check results"""
    return jsonify({
        'results': check_results,
        'last_check': last_check_time.isoformat() if last_check_time else None
    })

@app.route('/api/refresh')
def refresh():
    """API endpoint to trigger immediate refresh"""
    thread = threading.Thread(target=run_checks)
    thread.daemon = True
    thread.start()
    return jsonify({'status': 'refresh initiated'})

if __name__ == '__main__':
    try:
        # Run initial check in a separate thread to avoid blocking startup
        initial_check = threading.Thread(target=run_checks)
        initial_check.daemon = True
        initial_check.start()
        
        # Start background checker thread (checks every 60 seconds)
        checker_thread = threading.Thread(target=background_checker, args=(60,))
        checker_thread.daemon = True
        checker_thread.start()
        
        logging.info("Starting Flask app on http://0.0.0.0:5000")
        
        # Start Flask app
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except Exception as e:
        logging.error(f"Failed to start application: {e}")
        raise