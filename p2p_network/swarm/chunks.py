import hashlib, os


CHUNK_SIZE = 1024


# Bu fonksiyon dosyaları 1 mb chunklar halinde bölmek ve
# her chunkı index numarası, verisi ve hashi ile yield
# etmek için kullanılır
def chunk_file(path: str):
    # Pathi verilen dosya rb yani r(read) ve b(binary) 
    # formatında açılır
    with open(path, "rb") as f:
        # index 0 dan başlatılıp her okunan chunk için 
        # arttırılır, burda index özellikle dosyayı alan
        # node'un eksik mi yoksa dosyayı tam mı aldığını
        # anlamasını sağlar
        index = 0
        while True:
            # read çağrısı read sys calludur
            # chunk boyutu kadar okuma yapar
            data = f.read(CHUNK_SIZE)
            if not data:
                break
            # Burada return değil de yield kullanılmasının nedeni
            # yield belleği şişirmeden doğrudan diskten gelen 
            # verinin kullanılıp sonra RAM'e yüklemeden 
            # kullanılmasını sağlamasıdır
            yield index, data, hashlib.sha256(data).hexdigest()
            index += 1

# Bu klasil bir hash doğrulama fonksiyonudur
# SHA256 kullanılır
def verify_chunk(data: bytes, expected_hash: str) -> bool:
    return hashlib.sha256(data).hexdigest() == expected_hash
