import asyncio
from io.protocol import FramedProtocol

async def handle_client(reader, writer):
    msg = await FramedProtocol.read_message(reader)