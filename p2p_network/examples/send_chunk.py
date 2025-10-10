import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


import asyncio, struct
from framed_io.protocol import FramedProtocol
from swarm.chunks import chunk_file


async def send_file(path):
    reader, writer = await asyncio.open_connection("127.0.0.1", 9001)
    for i, data, h in chunk_file(path):
        header = {"type": "CHUNK", "index": i, "hash": h, "size": len(data)}
        await FramedProtocol.send_message(writer, header)
        writer.write(data)
        await writer.drain()
    await FramedProtocol.send_message(writer, {"type": "DONE"})
    writer.close()
    await writer.wait_closed()


asyncio.run(send_file("example.txt"))
