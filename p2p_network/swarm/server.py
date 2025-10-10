import asyncio
from swarm.peer import PeerConnection
from framed_io.protocol import FramedProtocol

class PeerServer:
    def __init__(self, host="127.0.0.1", port=9002, peer_id="nodeA", info_hash="test123"):
        self.host = host
        self.port = port
        self.peer_id = peer_id
        self.info_hash = info_hash
        self.peers = set()

    async def handle_client(self, reader, writer):
        msg = await FramedProtocol.read_message(reader)
        if msg["type"] == "HELLO":
            peer_id = msg["peer_id"]
            info_hash = msg["info_hash"]
            await FramedProtocol.send_message(writer, {"type": "WELCOME", "msg": "hello"})
            peer = PeerConnection(reader, writer, peer_id, info_hash)
            self.peers.add(peer)
            print(f"[+] New peer connected: {peer_id} ({writer.get_extra_info('peername')})")
            await peer.listen()

    async def start(self):
        server = await asyncio.start_server(self.handle_client, self.host, self.port)
        print(f"PeerServer listening on {self.host}:{self.port}")
        async with server:
            await server.serve_forever()
    