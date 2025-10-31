import subprocess
import sys
import time
import os
from pathlib import Path
import signal
import atexit

# ANSI color codes for Windows
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

# Store process handles for cleanup
processes = []

def cleanup_processes():
    """Cleanup all spawned processes on exit"""
    print(f"\n{Colors.YELLOW}Shutting down all services...{Colors.END}")
    for process in processes:
        try:
            process.terminate()
            process.wait(timeout=5)
        except:
            try:
                process.kill()
            except:
                pass
    print(f"{Colors.GREEN}✓ All services stopped{Colors.END}")

# Register cleanup handler
atexit.register(cleanup_processes)

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print(f"\n{Colors.YELLOW}Received interrupt signal...{Colors.END}")
    cleanup_processes()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def check_port(port):
    """Check if a port is available"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    return result == 0

def wait_for_service(url, max_attempts=30, delay=1):
    """Wait for a service to become available"""
    import urllib.request
    import urllib.error
    
    for attempt in range(max_attempts):
        try:
            urllib.request.urlopen(url, timeout=1)
            return True
        except:
            time.sleep(delay)
    return False

def start_service(name, path, port, command):
    """Start a service and return the process handle"""
    print(f"{Colors.CYAN}Starting {name} on port {port}...{Colors.END}")
    
    # Check if port is already in use
    if check_port(port):
        print(f"{Colors.YELLOW}⚠ Port {port} already in use. Service may already be running.{Colors.END}")
        return None
    
    # Start the service
    try:
        if sys.platform == 'win32':
            # Windows: Start without creating a new console window
            process = subprocess.Popen(
                command,
                cwd=path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:
            # Unix/Linux/Mac
            process = subprocess.Popen(
                command,
                cwd=path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
        
        processes.append(process)
        print(f"{Colors.GREEN}✓ {name} started (PID: {process.pid}){Colors.END}")
        return process
        
    except Exception as e:
        print(f"{Colors.RED}✗ Failed to start {name}: {e}{Colors.END}")
        return None

def main():
    """Main launcher function"""
    print(f"{Colors.BOLD}{Colors.HEADER}")
    print("="*80)
    print("  OmniStore AI Backend Launcher")
    print("="*80)
    print(f"{Colors.END}")
    
    # Get base directory
    base_dir = Path(__file__).parent.absolute()
    
    # Define services
    services = [
        {
            "name": "Backend API (Database)",
            "path": base_dir / "backend",
            "port": 8002,
            "command": [sys.executable, "api.py"],
            "health_url": "http://localhost:8002/health"
        },
        {
            "name": "Product Search Agent (a1)",
            "path": base_dir / "Agents" / "a1",
            "port": 8000,
            "command": [sys.executable, "api.py"],
            "health_url": "http://localhost:8000/health"
        },
        {
            "name": "Customer Support Agent (a2)",
            "path": base_dir / "Agents" / "a2",
            "port": 8001,
            "command": [sys.executable, "api.py"],
            "health_url": "http://localhost:8001/health"
        },
        {
            "name": "Orchestrator",
            "path": base_dir / "orchestrator",
            "port": 9000,
            "command": [sys.executable, "app.py"],
            "health_url": "http://localhost:9000/health"
        }
    ]
    
    # Check if all directories exist
    print(f"\n{Colors.CYAN}Checking service directories...{Colors.END}")
    for service in services:
        if not service["path"].exists():
            print(f"{Colors.RED}✗ Directory not found: {service['path']}{Colors.END}")
            sys.exit(1)
        if not (service["path"] / service["command"][1]).exists():
            print(f"{Colors.RED}✗ File not found: {service['path'] / service['command'][1]}{Colors.END}")
            sys.exit(1)
    print(f"{Colors.GREEN}✓ All directories and files found{Colors.END}")
    
    # Start all services
    print(f"\n{Colors.BOLD}{Colors.BLUE}Starting all services...{Colors.END}")
    print()
    
    started_services = []
    
    for service in services:
        process = start_service(
            service["name"],
            service["path"],
            service["port"],
            service["command"]
        )
        
        if process:
            started_services.append(service)
            time.sleep(2)  # Give service time to start
    
    # Wait for services to be ready
    print(f"\n{Colors.CYAN}Waiting for services to become ready...{Colors.END}")
    all_ready = True
    
    for service in started_services:
        print(f"  Checking {service['name']}...", end=" ")
        if wait_for_service(service["health_url"], max_attempts=15):
            print(f"{Colors.GREEN}✓ Ready{Colors.END}")
        else:
            print(f"{Colors.YELLOW}⚠ Timeout (may still be starting){Colors.END}")
            all_ready = False
    
    # Display status
    print()
    print(f"{Colors.BOLD}{Colors.GREEN}")
    print("="*80)
    print("  All Backend Services Running!")
    print("="*80)
    print(f"{Colors.END}")
    print()
    print(f"{Colors.CYAN}Service URLs:{Colors.END}")
    print(f"  • Backend API (Database): {Colors.BLUE}http://localhost:8002/docs{Colors.END}")
    print(f"  • Product Search (a1):    {Colors.BLUE}http://localhost:8000/docs{Colors.END}")
    print(f"  • Customer Support (a2):  {Colors.BLUE}http://localhost:8001/docs{Colors.END}")
    print(f"  • Orchestrator:           {Colors.BLUE}http://localhost:9000/docs{Colors.END}")
    print()
    print(f"{Colors.CYAN}Health Check:{Colors.END}              {Colors.BLUE}http://localhost:9000/health{Colors.END}")
    print()
    print(f"{Colors.YELLOW}Frontend Setup:{Colors.END}")
    print(f"  1. cd frontend/omnistore")
    print(f"  2. npm install  {Colors.YELLOW}(first time only){Colors.END}")
    print(f"  3. npm run dev")
    print(f"  4. Open {Colors.BLUE}http://localhost:3000{Colors.END}")
    print()
    print(f"{Colors.BOLD}Press Ctrl+C to stop all services{Colors.END}")
    print()
    
    # Keep running and monitor processes
    try:
        while True:
            time.sleep(1)
            
            # Check if any process has died
            for i, process in enumerate(processes):
                if process.poll() is not None:
                    service = started_services[i] if i < len(started_services) else None
                    if service:
                        print(f"{Colors.RED}✗ {service['name']} stopped unexpectedly{Colors.END}")
                        # Optionally restart here
                    
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    # Enable ANSI colors on Windows
    if sys.platform == 'win32':
        os.system('color')
        # Try to enable ANSI escape sequences
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except:
            pass
    
    main()
