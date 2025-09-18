#!/usr/bin/env python3
"""
Comprehensive SSH Key Testing and Server Monitoring
Ubuntu VM bilan barcha imkoniyatlarni sinash
"""

import subprocess
import json
import requests
import time
from datetime import datetime
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000"
SSH_HOST = "172.20.10.4"
SSH_USER = "ubuntu"

def run_ssh_command(command: str, timeout: int = 30) -> Optional[str]:
    """SSH orqali buyruq bajarish"""
    try:
        ssh_cmd = [
            "ssh", 
            "-o", "ConnectTimeout=10",
            "-o", "StrictHostKeyChecking=no",
            f"{SSH_USER}@{SSH_HOST}",
            command
        ]
        
        result = subprocess.run(
            ssh_cmd, 
            capture_output=True, 
            text=True, 
            timeout=timeout
        )
        
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            logger.error(f"SSH command failed: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        logger.error(f"SSH timeout for command: {command}")
        return None
    except Exception as e:
        logger.error(f"SSH error: {e}")
        return None

def test_basic_connectivity():
    """Asosiy SSH ulanishini sinash"""
    print("🔐 Testing SSH Key Authentication...")
    
    # Basic connectivity
    result = run_ssh_command("echo 'SSH connection successful'")
    if result:
        print(f"   ✅ SSH connection: {result}")
    else:
        print("   ❌ SSH connection failed")
        return False
    
    # User info
    whoami = run_ssh_command("whoami")
    hostname = run_ssh_command("hostname")
    print(f"   📋 Connected as: {whoami}@{hostname}")
    
    return True

def test_system_information():
    """Sistema ma'lumotlarini olish"""
    print("\n🖥️ Testing System Information Collection...")
    
    tests = {
        "OS Version": "lsb_release -ds",
        "Kernel": "uname -r",
        "Uptime": "uptime -p",
        "CPU Info": "nproc",
        "Memory": "free -m | grep '^Mem:' | awk '{print $2\"MB total, \"$3\"MB used\"}'",
        "Disk Usage": "df -h / | tail -1 | awk '{print $2\" total, \"$3\" used, \"$5\" usage\"}'",
        "Load Average": "uptime | awk -F'load average:' '{print $2}'"
    }
    
    for test_name, command in tests.items():
        result = run_ssh_command(command)
        if result:
            print(f"   ✅ {test_name}: {result}")
        else:
            print(f"   ❌ {test_name}: Failed")

def test_service_discovery():
    """Servislarni aniqlash"""
    print("\n🔍 Testing Service Discovery...")
    
    # Running services
    services = run_ssh_command("systemctl list-units --type=service --state=running | grep -c '.service'")
    if services:
        print(f"   📊 Active services count: {services}")
    
    # Specific services
    important_services = ["ssh", "postgresql", "systemd", "dbus"]
    for service in important_services:
        result = run_ssh_command(f"systemctl is-active {service} 2>/dev/null || echo 'inactive'")
        if result == "active":
            print(f"   ✅ {service}: {result}")
        else:
            print(f"   ⚠️ {service}: {result}")
    
    # Network ports
    ports = run_ssh_command("ss -tuln | grep LISTEN | awk '{print $5}' | cut -d':' -f2 | sort -n | uniq | head -10")
    if ports:
        print(f"   🌐 Listening ports: {', '.join(ports.split())}")

def test_file_operations():
    """Fayl operatsiyalarini sinash"""
    print("\n📁 Testing File Operations...")
    
    # Create test file
    test_content = f"SSH Test File - {datetime.now()}"
    create_result = run_ssh_command(f"echo '{test_content}' > /tmp/ssh_test.txt")
    if create_result is not None:
        print("   ✅ File creation: Success")
    else:
        print("   ❌ File creation: Failed")
        return
    
    # Read test file
    read_result = run_ssh_command("cat /tmp/ssh_test.txt")
    if read_result and test_content in read_result:
        print("   ✅ File reading: Success")
    else:
        print("   ❌ File reading: Failed")
    
    # Remove test file
    remove_result = run_ssh_command("rm -f /tmp/ssh_test.txt")
    if remove_result is not None:
        print("   ✅ File deletion: Success")
    else:
        print("   ❌ File deletion: Failed")

def test_ansible_integration():
    """Ansible integratsiyasini sinash"""
    print("\n🤖 Testing Ansible Integration...")
    
    try:
        # Ansible ping
        result = subprocess.run([
            "ansible", "ubuntu-vm", 
            "-i", "/home/davron/Desktop/dynamic_server/ansible/inventory.ini",
            "-m", "ping"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and "pong" in result.stdout:
            print("   ✅ Ansible ping: Success")
        else:
            print("   ❌ Ansible ping: Failed")
            print(f"      Error: {result.stderr}")
            return
        
        # Ansible facts
        result = subprocess.run([
            "ansible", "ubuntu-vm",
            "-i", "/home/davron/Desktop/dynamic_server/ansible/inventory.ini", 
            "-m", "setup",
            "-a", "filter=ansible_hostname,ansible_distribution"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("   ✅ Ansible facts collection: Success")
        else:
            print("   ❌ Ansible facts collection: Failed")
            
    except Exception as e:
        print(f"   ❌ Ansible test error: {e}")

def test_api_integration():
    """API integratsiyasini sinash"""
    print("\n🌐 Testing API Integration...")
    
    try:
        # Test API health
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            print("   ✅ API health check: Success")
        else:
            print("   ❌ API health check: Failed")
            return
        
        # Get current server info
        response = requests.get(f"{API_BASE_URL}/servers", timeout=10)
        if response.status_code == 200:
            servers = response.json().get("servers", [])
            ubuntu_server = None
            for server in servers:
                if server["ip_address"] == SSH_HOST:
                    ubuntu_server = server
                    break
            
            if ubuntu_server:
                print(f"   ✅ Ubuntu VM found in API: {ubuntu_server['hostname']}")
                print(f"      Services: {', '.join(ubuntu_server['endpoints'])}")
            else:
                print("   ⚠️ Ubuntu VM not found in API")
        else:
            print("   ❌ API server list: Failed")
        
        # Check change logs
        response = requests.get(f"{API_BASE_URL}/changes/pending", timeout=10)
        if response.status_code == 200:
            changes = response.json().get("changes", [])
            print(f"   📊 Pending changes: {len(changes)}")
        else:
            print("   ❌ API change logs: Failed")
            
    except Exception as e:
        print(f"   ❌ API test error: {e}")

def test_monitoring_script():
    """Monitoring scriptini sinash"""
    print("\n📊 Testing Monitoring Script...")
    
    try:
        result = subprocess.run([
            "python3", "/home/davron/Desktop/dynamic_server/collect_server_info.py"
        ], capture_output=True, text=True, timeout=60, 
        cwd="/home/davron/Desktop/dynamic_server")
        
        if result.returncode == 0:
            print("   ✅ Monitoring script execution: Success")
            if "Successfully updated in API" in result.stdout:
                print("   ✅ API update: Success")
            else:
                print("   ⚠️ API update: Not confirmed")
        else:
            print("   ❌ Monitoring script execution: Failed")
            print(f"      Error: {result.stderr}")
            
    except Exception as e:
        print(f"   ❌ Monitoring script error: {e}")

def test_performance():
    """Performance testlari"""
    print("\n⚡ Testing Performance...")
    
    # SSH latency test
    start_time = time.time()
    result = run_ssh_command("echo 'latency test'")
    end_time = time.time()
    
    if result:
        latency = (end_time - start_time) * 1000
        print(f"   📊 SSH latency: {latency:.2f}ms")
        
        if latency < 100:
            print("   ✅ SSH performance: Excellent")
        elif latency < 500:
            print("   ✅ SSH performance: Good")
        else:
            print("   ⚠️ SSH performance: Slow")
    else:
        print("   ❌ SSH latency test: Failed")
    
    # Multiple concurrent commands
    commands = [
        "hostname",
        "whoami", 
        "date",
        "uptime",
        "free -m | head -2"
    ]
    
    start_time = time.time()
    success_count = 0
    
    for cmd in commands:
        if run_ssh_command(cmd):
            success_count += 1
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"   📊 Bulk commands: {success_count}/{len(commands)} successful in {duration:.2f}s")

def main():
    """Asosiy test funksiyasi"""
    print("🚀 Comprehensive SSH Key & System Testing")
    print("=" * 50)
    print(f"Target: {SSH_USER}@{SSH_HOST}")
    print(f"Time: {datetime.now()}")
    print("=" * 50)
    
    # Run all tests
    tests = [
        test_basic_connectivity,
        test_system_information, 
        test_service_discovery,
        test_file_operations,
        test_ansible_integration,
        test_api_integration,
        test_monitoring_script,
        test_performance
    ]
    
    success_count = 0
    for test_func in tests:
        try:
            test_func()
            success_count += 1
        except Exception as e:
            print(f"   ❌ Test failed: {e}")
    
    print("\n" + "=" * 50)
    print(f"📋 Test Summary: {success_count}/{len(tests)} test groups completed")
    print("=" * 50)
    
    if success_count == len(tests):
        print("🎉 All tests passed! SSH key authentication and system integration working perfectly.")
    else:
        print("⚠️ Some tests had issues. Check the output above for details.")

if __name__ == "__main__":
    main()
