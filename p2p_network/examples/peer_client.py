import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio
from swarm.peer import PeerConnection


async def run_client():
    reader, writer = await asyncio.open_connection("127.0.0.1", 9002)
    conn = PeerConnection(reader, writer, peer_id="nodeB", info_hash="test123")
    await conn.handshake()
    await conn.send({"type": "PING"})
    print("hellloooooo")
    await asyncio.sleep(1)
    await conn.send({"type": "GOODBYE"})
    conn.close()

asyncio.run(run_client())