import asyncio, json, struct

class FramedProtocol:
    HEADER_LEN = 4


    @staticmethod
    async def send_message(writer: asyncio.StreamWriter, message: dict):
        data = json.dump(message).encode()
        writer.write(struct.pack(">I", len(data)) + data)
        await writer.drain()

    @staticmethod
    async def read_message(reader: asyncio.StreamReader) -> dict:
        header = await reader.readexactly(FramedProtocol.HEADER_LEN)
        (length,) = struct.unpack(">I", header)
        payload = await reader.readexactly(length)
        return json.loads(payload.decode())