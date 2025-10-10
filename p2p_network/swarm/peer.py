import asyncio
from framed_io.protocol import FramedProtocol

class PeerConnection:
    def __init__(self, reader, writer, peer_id=None, info_hash=None):
        self.reader = reader
        self.writer = writer
        self.peer_id = peer_id
        self.info_hash = info_hash
        self.remote_addr = writer.get_extra_info("peername")

    async def handshake(self):
        await FramedProtocol.send_message(self.writer, {
            "type": "HELLO",
            "peer_id": self.peer_id,
            "info_hash": self.info_hash
        })

        msg = await FramedProtocol.read_message(self.reader)
        if msg.get("type") != "WELCOME":
            raise ValueError("Invalid handshake")
        print(f"[+] Connected to {self.remote_addr}")

    async def listen(self):
        while True:
            try:
                msg = await FramedProtocol.read_message(self.reader)
            except asyncio.IncompleteReadError:
                print(f"[-] Connection closed: {self.remote_addr}")
                break
            await self.handle_message(msg)

    async def handle_message(self, msg):
        if msg["type"] == "GOODBYE":
            print(f"Peer {self.remote_addr} says goodbye")
            self.writer.close()
        else:
            print(f"Message from {self.remote_addr}: {msg}")

    async def send(self, msg: dict):
        await FramedProtocol.send_message(self.writer, msg)

    def close(self):
        self.writer.close()