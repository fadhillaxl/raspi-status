#!/usr/bin/env python3
"""
Raspberry Pi System Status WebSocket Server
Broadcasts system status to connected clients
"""
import asyncio
import websockets
import psutil
import json
from datetime import datetime
import time

def get_cpu_temperature():
    """Get CPU temperature from Raspberry Pi"""
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            temp = float(f.read()) / 1000.0
            return temp
    except:
        return 0.0

def get_network_data_rate(interval=1):
    """Calculate network data rate in KB/s"""
    net_io_start = psutil.net_io_counters()
    time.sleep(interval)
    net_io_end = psutil.net_io_counters()
    
    bytes_sent = net_io_end.bytes_sent - net_io_start.bytes_sent
    bytes_recv = net_io_end.bytes_recv - net_io_start.bytes_recv
    total_bytes = bytes_sent + bytes_recv
    
    return total_bytes / 1024.0

def get_system_status():
    """Get comprehensive Raspberry Pi system status"""
    status = {
        "raspberry_pi_online": True,
        "data_rate": get_network_data_rate(0.5),
        "cpu_usage": psutil.cpu_percent(interval=0.5),
        "temperature": get_cpu_temperature(),
        "uptime": time.time() - psutil.boot_time(),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    return status

async def send_status(websocket):
    """Send system status to a connected client"""
    try:
        while True:
            status = get_system_status()
            await websocket.send(json.dumps(status))
            await asyncio.sleep(2)  # Send update every 2 seconds
    except websockets.exceptions.ConnectionClosed:
        print("Client disconnected")

async def handler(websocket, path):
    """Handle WebSocket connections"""
    print(f"Client connected from {websocket.remote_address}")
    await send_status(websocket)

async def main():
    """Start WebSocket server"""
    host = "0.0.0.0"  # Listen on all interfaces
    port = 8765
    
    print(f"Starting WebSocket server on ws://{host}:{port}")
    async with websockets.serve(handler, host, port):
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(main())