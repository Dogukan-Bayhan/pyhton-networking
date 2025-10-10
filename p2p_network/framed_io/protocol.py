import asyncio, json, struct

class FramedProtocol:
    HEADER_LEN = 4


    @staticmethod
    async def send_message(writer: asyncio.StreamWriter, message: dict):
        # Gönderilecek veri bir dict olarak gelir
        # ve sonrasında onu bir json objesine encode eder
        data = json.dumps(message).encode()
        # Bu json objesi write edilir ve başına
        # datanın uzunluğu bir unsigned int olarak eklenir
        writer.write(struct.pack(">I", len(data)) + data)
        # TCP bufferına verinin yazılmasını garanti eder
        await writer.drain()

    @staticmethod
    async def read_message(reader: asyncio.StreamReader) -> dict:
        # Burada readexactly kullanılma nedeni header 
        # ile gelen uzunluk bilgisini kesin almak (4byte)
        header = await reader.readexactly(FramedProtocol.HEADER_LEN)
        # Headerdan gelen uzunluk unpack edilir
        (length,) = struct.unpack(">I", header)
        # Şimdi de istenen uzunluk kadar bilgi kesin okunur
        payload = await reader.readexactly(length)
        # decode edilmiş bilgi bir dict olarak döner
        return json.loads(payload.decode())