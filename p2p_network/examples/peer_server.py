import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import asyncio
from swarm.server import PeerServer

asyncio.run(PeerServer().start())
