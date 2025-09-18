#!/usr/bin/env python3
"""
Manual YAML Update Helper
Change log asosida Ansible inventory va playbook fayllarini yangilash
"""

import json
import requests
import yaml
from pathlib import Path
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000"
ANSIBLE_DIR = Path("/home/davron/Desktop/dynamic_server/ansible")

def get_pending_changes():
    """Pending change loglarni olish"""
    try:
        response = requests.get(f"{API_BASE_URL}/changes/pending")
        if response.status_code == 200:
            return response.json().get("changes", [])
        return []
    except Exception as e:
        logger.error(f"Error fetching changes: {e}")
        return []

def get_all_servers():
    """Barcha serverlarni olish"""
    try:
        response = requests.get(f"{API_BASE_URL}/servers")
        if response.status_code == 200:
            return response.json().get("servers", [])
        return []
    except Exception as e:
        logger.error(f"Error fetching servers: {e}")
        return []

def update_inventory_file(servers):
    """Inventory faylni yangilash"""
    inventory_file = ANSIBLE_DIR / "inventory.ini"
    
    # Backup yaratish
    backup_file = ANSIBLE_DIR / f"inventory.ini.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    if inventory_file.exists():
        inventory_file.rename(backup_file)
        logger.info(f"Backup created: {backup_file}")
    
    # Yangi inventory yaratish
    inventory_content = """# Ansible Inventory for Dynamic Server Management
# Auto-generated from API data
# Generated at: {timestamp}

[child_servers]
""".format(timestamp=datetime.now().isoformat())
    
    for server in servers:
        # SSH key yo'lini aniqlash
        if server["username"] == "ubuntu":
            ssh_key = "~/.ssh/id_rsa"
        else:
            ssh_key = f"~/.ssh/{server['username']}_key"
        
        inventory_content += f"{server['hostname']} ansible_host={server['ip_address']} ansible_user={server['username']} ansible_ssh_private_key_file={ssh_key}\n"
    
    inventory_content += """
# Example group configurations
[webservers]
# Add servers with http/https endpoints here

[databases] 
# Add servers with database endpoints here

[monitoring]
# Add servers for monitoring purposes
"""
    
    inventory_file.write_text(inventory_content)
    logger.info(f"Updated inventory file: {inventory_file}")

def create_service_playbook(servers):
    """Servis ma'lumotlari asosida playbook yaratish"""
    playbook_file = ANSIBLE_DIR / "update_services.yml"
    
    playbook_data = {
        "name": "Update server configurations based on detected services",
        "hosts": "child_servers",
        "become": "yes",
        "vars": {
            "server_configs": {}
        },
        "tasks": []
    }
    
    # Har bir server uchun konfiguratsiya
    for server in servers:
        server_config = {
            "hostname": server["hostname"],
            "ip_address": server["ip_address"],
            "services": server["endpoints"],
            "last_updated": server["last_updated"]
        }
        playbook_data["vars"]["server_configs"][server["hostname"]] = server_config
        
        # Servis-specific tasklar
        if any("postgresql" in endpoint for endpoint in server["endpoints"]):
            playbook_data["tasks"].append({
                "name": f"Ensure PostgreSQL is running on {server['hostname']}",
                "service": {
                    "name": "postgresql",
                    "state": "started",
                    "enabled": "yes"
                },
                "when": f"inventory_hostname == '{server['hostname']}'"
            })
        
        if any("nginx" in endpoint or "http:80" in endpoint for endpoint in server["endpoints"]):
            playbook_data["tasks"].append({
                "name": f"Ensure Nginx is running on {server['hostname']}",
                "service": {
                    "name": "nginx", 
                    "state": "started",
                    "enabled": "yes"
                },
                "when": f"inventory_hostname == '{server['hostname']}'"
            })
        
        if any("docker" in endpoint for endpoint in server["endpoints"]):
            playbook_data["tasks"].append({
                "name": f"Ensure Docker is running on {server['hostname']}",
                "service": {
                    "name": "docker",
                    "state": "started", 
                    "enabled": "yes"
                },
                "when": f"inventory_hostname == '{server['hostname']}'"
            })
    
    # Playbook faylga yozish
    with open(playbook_file, 'w') as f:
        yaml.dump([playbook_data], f, default_flow_style=False, indent=2)
    
    logger.info(f"Created service playbook: {playbook_file}")

def mark_changes_applied(change_ids):
    """Change loglarni applied deb belgilash"""
    for change_id in change_ids:
        try:
            response = requests.put(
                f"{API_BASE_URL}/changes/{change_id}/status",
                json={"applied_to_ansible": "applied"},
                headers={"Content-Type": "application/json"}
            )
            if response.status_code == 200:
                logger.info(f"Marked change {change_id} as applied")
            else:
                logger.error(f"Failed to mark change {change_id} as applied")
        except Exception as e:
            logger.error(f"Error marking change {change_id}: {e}")

def main():
    """Asosiy funksiya"""
    logger.info("Starting manual YAML update process...")
    
    # Pending changes olish
    changes = get_pending_changes()
    logger.info(f"Found {len(changes)} pending changes")
    
    if not changes:
        logger.info("No pending changes found")
        return
    
    # Change loglarni ko'rsatish
    print("\n📋 Pending Changes:")
    for i, change in enumerate(changes, 1):
        print(f"   {i}. {change['change_type'].upper()}: {change['hostname']}")
        print(f"      Description: {change['change_description']}")
        print(f"      Created: {change['created_at']}")
        print()
    
    # Tasdiqlash
    confirm = input("Do you want to update YAML files based on these changes? (y/N): ")
    if confirm.lower() != 'y':
        logger.info("Update cancelled by user")
        return
    
    # Barcha serverlarni olish
    servers = get_all_servers()
    logger.info(f"Retrieved {len(servers)} servers from API")
    
    # YAML fayllarni yangilash
    update_inventory_file(servers)
    create_service_playbook(servers)
    
    # Change loglarni applied deb belgilash
    change_ids = [change["id"] for change in changes]
    mark_changes_applied(change_ids)
    
    print("\n✅ YAML files updated successfully!")
    print(f"   - Updated inventory: {ANSIBLE_DIR}/inventory.ini")
    print(f"   - Created playbook: {ANSIBLE_DIR}/update_services.yml")
    print(f"   - Marked {len(change_ids)} changes as applied")
    
    print("\n🚀 Next steps:")
    print("   1. Review the generated files")
    print("   2. Test with: ansible-playbook -i inventory.ini update_services.yml --check")
    print("   3. Apply with: ansible-playbook -i inventory.ini update_services.yml")

if __name__ == "__main__":
    main()
