import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


import asyncio
from framed_io.protocol import FramedProtocol

async def handle_client(reader, writer):
    msg = await FramedProtocol.read_message(reader)
    print("Client says:", msg)
    await FramedProtocol.send_message(writer, {"type": "WELCOME", "msg": "Hello peer!"})
    writer.close()
    await writer.wait_closed()

async def main():
    server = await asyncio.start_server(handle_client, "127.0.0.1", 9000)
    print("Server listening on 127.0.0.1:9000")
    async with server:
        await server.serve_forever()

asyncio.run(main())