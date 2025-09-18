#!/bin/bash
# VM da o'zgarishlar qilish va monitoring ko'rish

echo "🔍 VM da yangi servis qo'shish simulatsiyasi"

echo "1. Hozirgi holatni ko'raylik:"
curl -s http://localhost:8000/servers/3 | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f'Server: {data[\"hostname\"]}')
print(f'Services: {\", \".join(data[\"endpoints\"])}')
print(f'Last updated: {data[\"last_updated\"]}')
"

echo -e "\n2. VM da test servis ishga tushiramiz (port 9999):"
ssh ubuntu@172.20.10.4 "
echo 'Test servis ishga tushirilmoqda...'
nohup python3 -c '
import socket
import time
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((\"0.0.0.0\", 9999))
server.listen(1)
print(\"Test server listening on port 9999\")
while True:
    time.sleep(1)
' > /tmp/test_server.log 2>&1 &
echo 'Test server started on port 9999'
sleep 2
ss -tuln | grep 9999 || echo 'Port 9999 not yet active'
"

echo -e "\n3. Monitoring script ishga tushiramiz:"
cd /home/davron/Desktop/dynamic_server
python3 collect_server_info.py

echo -e "\n4. Yangi holatni ko'raylik:"
curl -s http://localhost:8000/servers/3 | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f'Server: {data[\"hostname\"]}')
print(f'Services: {\", \".join(data[\"endpoints\"])}')
print(f'Last updated: {data[\"last_updated\"]}')
"

echo -e "\n5. Change log ni ko'raylik:"
curl -s http://localhost:8000/changes/pending | python3 -c "
import sys, json
data = json.load(sys.stdin)
if data['changes']:
    latest = data['changes'][0]
    print(f'Latest change: {latest[\"change_description\"]}')
    print(f'Created at: {latest[\"created_at\"]}')
else:
    print('No new changes found')
"

echo -e "\n6. Test serverni to'xtatamiz:"
ssh ubuntu@172.20.10.4 "pkill -f 'python3.*9999' || echo 'No process found'"
