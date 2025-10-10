import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


import asyncio
from framed_io.protocol import FramedProtocol

async def client():
    reader, writer = await asyncio.open_connection("127.0.0.1", 9000)
    await FramedProtocol.send_message(writer, {"type": "HELLO", "msg": "hi server!"})
    response = await FramedProtocol.read_message(reader)
    print("Server", response)
    writer.close()
    await writer.wait_closed()

asyncio.run(client())