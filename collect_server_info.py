#!/usr/bin/env python3
"""
Server Information Collector
SSH orqali serverlardan ma'lumot yig'adi va API ga yuboradi
"""

import subprocess
import json
import requests
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000"

def run_ssh_command(host: str, username: str, command: str) -> Optional[str]:
    """SSH orqali buyruq bajarish"""
    try:
        ssh_cmd = [
            "ssh", 
            "-o", "ConnectTimeout=10",
            "-o", "StrictHostKeyChecking=no",
            f"{username}@{host}",
            command
        ]
        
        result = subprocess.run(
            ssh_cmd, 
            capture_output=True, 
            text=True, 
            timeout=30
        )
        
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            logger.error(f"SSH command failed for {host}: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        logger.error(f"SSH timeout for {host}")
        return None
    except Exception as e:
        logger.error(f"SSH error for {host}: {e}")
        return None

def collect_server_info(host: str, username: str = "ubuntu") -> Optional[Dict]:
    """Server ma'lumotlarini yig'ish"""
    logger.info(f"Collecting info from {username}@{host}")
    
    # Hostname olish
    hostname = run_ssh_command(host, username, "hostname")
    if not hostname:
        return None
    
    # OS ma'lumotlari
    os_info = run_ssh_command(host, username, "lsb_release -ds 2>/dev/null || cat /etc/os-release | grep PRETTY_NAME | cut -d'=' -f2 | tr -d '\"'")
    
    # Kernel version
    kernel = run_ssh_command(host, username, "uname -r")
    
    # Running services (ports)
    ports_output = run_ssh_command(host, username, "ss -tuln | grep LISTEN | awk '{print $5}' | cut -d':' -f2 | sort -n | uniq")
    
    endpoints = []
    if ports_output:
        ports = ports_output.split('\n')
        for port in ports:
            port = port.strip()
            if port and port.isdigit():
                port_num = int(port)
                # Common service names
                service_name = get_service_name(port_num)
                endpoints.append(f"{service_name}:{port}")
    
    # Memory va CPU ma'lumotlari
    memory = run_ssh_command(host, username, "free -m | grep '^Mem:' | awk '{print $2\"MB total, \"$3\"MB used, \"$7\"MB available\"}'")
    cpu_info = run_ssh_command(host, username, "nproc")
    cpu_model = run_ssh_command(host, username, "grep 'model name' /proc/cpuinfo | head -1 | cut -d':' -f2 | sed 's/^ *//'")
    uptime = run_ssh_command(host, username, "uptime -p")
    
    # Disk usage
    disk_usage = run_ssh_command(host, username, "df -h / | tail -1 | awk '{print $2\" total, \"$3\" used, \"$4\" available (\"$5\" used)\"}'")
    
    # Load average
    load_avg = run_ssh_command(host, username, "uptime | awk -F'load average:' '{print $2}' | sed 's/^ *//'")
    
    # Network interface info
    network_info = run_ssh_command(host, username, "ip addr show | grep 'inet ' | grep -v '127.0.0.1' | head -1 | awk '{print $2}' | cut -d'/' -f1")
    
    # Running services count
    services_count = run_ssh_command(host, username, "systemctl list-units --type=service --state=running | grep -c '.service'")
    
    return {
        "hostname": hostname,
        "ip_address": host,
        "username": username,
        "endpoints": endpoints,
        "system_info": {
            "os": os_info,
            "kernel": kernel,
            "memory": memory,
            "cpu_cores": cpu_info,
            "cpu_model": cpu_model,
            "uptime": uptime,
            "disk_usage": disk_usage,
            "load_average": load_avg,
            "network_ip": network_info,
            "active_services": services_count
        }
    }

def get_service_name(port: int) -> str:
    """Port raqamiga qarab service nomini aniqlash"""
    common_ports = {
        22: "ssh",
        80: "http",
        443: "https",
        3306: "mysql",
        5432: "postgresql",
        6379: "redis",
        27017: "mongodb",
        8000: "http-alt",
        8080: "http-proxy",
        9000: "portainer",
        53: "dns",
        25: "smtp",
        110: "pop3",
        143: "imap",
        631: "cups",
        2376: "docker"
    }
    return common_ports.get(port, "custom")

def update_server_via_api(server_info: Dict) -> bool:
    """API orqali server ma'lumotlarini yangilash"""
    try:
        # Avval serverning mavjudligini tekshirish
        response = requests.get(f"{API_BASE_URL}/servers")
        if response.status_code != 200:
            logger.error("Failed to get servers list")
            return False
        
        servers = response.json().get("servers", [])
        existing_server = None
        
        # IP address bo'yicha topish
        for server in servers:
            if server["ip_address"] == server_info["ip_address"]:
                existing_server = server
                break
        
        # API uchun ma'lumotlarni tayyorlash
        api_data = {
            "hostname": server_info["hostname"],
            "ip_address": server_info["ip_address"],
            "username": server_info["username"],
            "endpoints": server_info["endpoints"]
        }
        
        if existing_server:
            # Mavjud serverni yangilash
            server_id = existing_server["id"]
            response = requests.put(
                f"{API_BASE_URL}/servers/{server_id}",
                json=api_data,
                headers={"Content-Type": "application/json"}
            )
            action = "updated"
        else:
            # Yangi server yaratish
            response = requests.post(
                f"{API_BASE_URL}/servers",
                json=api_data,
                headers={"Content-Type": "application/json"}
            )
            action = "created"
        
        if response.status_code in [200, 201]:
            logger.info(f"Server {action} successfully: {server_info['hostname']}")
            return True
        else:
            logger.error(f"API request failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error updating server via API: {e}")
        return False

def main():
    """Asosiy funksiya"""
    # Test uchun Ubuntu VM
    servers_to_check = [
        {"host": "172.20.10.4", "username": "ubuntu"},
        # Qo'shimcha serverlar qo'shish mumkin
        # {"host": "192.168.1.100", "username": "ubuntu"},
    ]
    
    for server_config in servers_to_check:
        logger.info(f"Processing server: {server_config['host']}")
        
        # Ma'lumot yig'ish
        server_info = collect_server_info(
            server_config["host"], 
            server_config["username"]
        )
        
        if server_info:
            print(f"\n📊 Server Info for {server_info['hostname']}:")
            print(f"   IP: {server_info['ip_address']}")
            print(f"   Endpoints: {', '.join(server_info['endpoints'])}")
            if server_info.get('system_info'):
                sys_info = server_info['system_info']
                print(f"   OS: {sys_info.get('os', 'Unknown')}")
                print(f"   Kernel: {sys_info.get('kernel', 'Unknown')}")
                print(f"   CPU: {sys_info.get('cpu_cores', 'Unknown')} cores - {sys_info.get('cpu_model', 'Unknown')}")
                print(f"   Memory: {sys_info.get('memory', 'Unknown')}")
                print(f"   Disk: {sys_info.get('disk_usage', 'Unknown')}")
                print(f"   Load: {sys_info.get('load_average', 'Unknown')}")
                print(f"   Uptime: {sys_info.get('uptime', 'Unknown')}")
                print(f"   Services: {sys_info.get('active_services', 'Unknown')} active")
            
            # API ga yuborish
            if update_server_via_api(server_info):
                print(f"   ✅ Successfully updated in API")
            else:
                print(f"   ❌ Failed to update in API")
        else:
            logger.error(f"Failed to collect info from {server_config['host']}")

if __name__ == "__main__":
    main()
