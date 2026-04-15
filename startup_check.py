#!/usr/bin/env python
"""
Startup verification script for SMM Tool.
Run this to verify your deployment is ready.

Usage:
    python startup_check.py
"""

import subprocess
import sys
import json
from pathlib import Path

def run_command(cmd, check=False):
    """Run a shell command and return output."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        return result.returncode == 0, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)

def check_docker():
    """Check if Docker is installed and running."""
    print("🐳 Checking Docker...")
    success, output = run_command("docker --version")
    if success:
        print(f"   ✅ {output.strip()}")
        return True
    else:
        print(f"   ❌ Docker not found or not running")
        print(f"      Install from: https://www.docker.com/products/docker-desktop")
        return False

def check_docker_compose():
    """Check if Docker Compose is available."""
    print("📦 Checking Docker Compose...")
    success, output = run_command("docker-compose --version")
    if success:
        print(f"   ✅ {output.strip()}")
        return True
    else:
        print(f"   ❌ Docker Compose not available")
        return False

def check_compose_config():
    """Check if docker-compose.yml is valid."""
    print("⚙️  Checking docker-compose.yml...")
    success, output = run_command("docker-compose config --quiet")
    if success:
        print(f"   ✅ Configuration is valid")
        return True
    else:
        print(f"   ❌ Invalid configuration: {output}")
        return False

def check_env_file():
    """Check if .env file exists and is configured."""
    print("📝 Checking .env configuration...")
    env_path = Path(".env")
    if not env_path.exists():
        print(f"   ⚠️  .env file not found")
        print(f"      Run: cp .env.example .env")
        return False
    
    with open(env_path) as f:
        content = f.read()
    
    if "your_key" in content or "change-this" in content:
        print(f"   ⚠️  .env file has default/placeholder values")
        print(f"      Edit .env and set your API keys and settings")
    else:
        print(f"   ✅ .env file configured")
    
    return True

def check_disk_space():
    """Check available disk space."""
    print("💾 Checking disk space...")
    import shutil
    stat = shutil.disk_usage("/")
    free_gb = stat.free / (1024**3)
    
    if free_gb < 5:
        print(f"   ⚠️  Low disk space: {free_gb:.1f}GB available")
        print(f"      Need at least 5GB for Docker images")
        return False
    else:
        print(f"   ✅ Enough disk space: {free_gb:.1f}GB available")
        return True

def check_network_ports():
    """Check if required ports are available."""
    print("🔌 Checking network ports...")
    ports = {
        "3000": "Frontend",
        "8000": "API",
        "5432": "PostgreSQL",
        "6379": "Redis"
    }
    
    all_free = True
    for port, service in ports.items():
        success, _ = run_command(f"netstat -ano 2>/dev/null | findstr :{port}")
        if success and sys.platform.startswith("win"):
            print(f"   ⚠️  Port {port} ({service}) may be in use")
            all_free = False
        else:
            print(f"   ✅ Port {port} ({service}) available")
    
    return all_free

def check_files_exist():
    """Check if critical files exist."""
    print("📂 Checking required files...")
    required_files = [
        "docker-compose.yml",
        "Dockerfile",
        "frontend/Dockerfile",
        "frontend/nginx.conf",
        "backend/main.py",
        "backend/requirements.txt",
        "frontend/package.json",
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} - NOT FOUND")
            all_exist = False
    
    return all_exist

def main():
    """Run all checks."""
    print("\n")
    print("=" * 60)
    print("  Social Media Monitoring Tool - Startup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Docker Installation", check_docker),
        ("Docker Compose", check_docker_compose),
        ("Compose Configuration", check_compose_config),
        ("Environment File", check_env_file),
        ("Disk Space", check_disk_space),
        ("Network Ports", check_network_ports),
        ("Required Files", check_files_exist),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append(result)
        except Exception as e:
            print(f"   ⚠️  Error during check: {e}")
            results.append(False)
        print()
    
    # Summary
    print("=" * 60)
    if all(results):
        print("✅ All checks passed! Ready to deploy:")
        print()
        print("   Windows: deploy.bat")
        print("   Linux/Mac: ./deploy.sh")
        print()
        print("   Or manually: docker-compose build && docker-compose up -d")
        print()
        return 0
    else:
        print("⚠️  Some checks failed. Please fix issues above.")
        print()
        print("   For help:")
        print("   - See DEPLOYMENT.md")
        print("   - See QUICKSTART.md")
        print()
        return 1

if __name__ == "__main__":
    sys.exit(main())
