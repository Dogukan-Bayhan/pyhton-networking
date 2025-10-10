import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio, struct
from framed_io.protocol import FramedProtocol
from swarm.chunks import verify_chunk


async def handle(reader, writer):
    while True:
        msg = await FramedProtocol.read_message(reader)
        if msg["type"] == "DONE":
            print("File transfer done.")
            break
        data = await reader.readexactly(msg["size"])
        ok = verify_chunk(data, msg["hash"])
        print(f"Chunk {msg['index']} {'OK' if ok else 'CORRUPT'}")

async def main():
    server = await asyncio.start_server(handle, "127.0.0.1", 9001)
    print("Listening on 9001")
    async with server:
        await server.serve_forever()

asyncio.run(main())