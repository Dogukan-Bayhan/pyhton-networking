import socket
import sys
import selectors
import types
import time

# IO multiplexing için burada select kullanıyoruz


# Client bağlandığında çalışacak fonksiyon
def accept_wrapper(sock):
    # Connection nesnesi gelen socketten alınır 
    conn, addr = sock.accept()
    print(f"Accepted connection from {addr}")
    # Burada recv sırasında beklememek için bloklama engellenir
    conn.setblocking(False)
    # Her gelen connection için bir data objesi oluşturulur
    data = types.SimpleNamespace(addr=addr, inb=b"", outb=b"")
    events = selectors.EVENT_READ | selectors.EVENT_WRITE
    # Bu yeni connection eventler ve data ile izlenir
    sel.register(conn, events, data=data)

# Server ile client arasında veri alışverişi olurken
# çağırılacak fonksiyon
def service_connection(key, mask):
    # key üzerinden socket objesi ve data alınır
    sock = key.fileobj
    data = key.data

    # mask Read mi Write mı kontrol edilir
    if mask & selectors.EVENT_READ:
        recv_data = sock.recv(1024)
        if recv_data:
            # Gelen data outb üzerine yazılır 
            # bu da selector ile izlenmiş olur ve 
            # events = sel.select(timeout=None) kodu döngüde
            # gelindiğinde tekrardan tetiklenir
            data.outb += recv_data
        else:
            print(f"Closing connection to {data.addr}")
            sel.unregister(sock)
            sock.close()
    if mask & selectors.EVENT_WRITE:
        # Eğer server veri yazdıysa tetiklenir ve print edilir
        if data.outb:
            print(f"Echoing {data.outb!r} to {data.addr}")
            # Veri clienta gönderilir
            # send() blocking değildir ve 
            # verinin bufferda yer kaldığı kadar
            # olan kısmını gönderir ve gönderdiği byte sayısını
            # döner
            sent = sock.send(data.outb)  
            # Burada kalan kısım tekrardan gönderilmek üzere
            # dataya yazılır
            # sendall() kullanılmaz çünkü blocking bir 
            # syscalldur
            data.outb = data.outb[sent:]


# Normalde server içerisinde 
# accept() -> Yeni bir bağlantı bekler
# recv() -> Veri almayı bekler
# send() -> Veri göndermeye çalışır
# connect() -> Sunucuya bağlanmaya çalışır
# metodları blocking metodlardır 
# Bu metod çağrılarından sonra therad bloklanır ve 
# context switch olur genel anlamda
# Bunu önlemek için ise select ile none blocking yapı oluşturulur
sel = selectors.DefaultSelector()

host, port = sys.argv[1], int(sys.argv[2])
lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
lsock.bind((host, port))
lsock.listen()
print(f"Listening on {(host, port)}")

# Bloklanma olayı devre dışı bırakılır
lsock.setblocking(False)
# lsock socketi izlenmek için kaydedilir
sel.register(lsock, selectors.EVENT_READ, data=None)

try:
    while True:
        # Burada bir bloklanma olur fakat bu
        # bloklanma herhangi bir clientın bağlanması
        # ya da mesaj gelmesi anında iptal edilir
        events = sel.select(timeout=None)
        for key, mask in events:
            if key.data is None:
                # Eğer bir accept olayı tetiklenirse
                # event key içerisinde bir veri yoktur
                # Bundan dolayı yeni bir connection oluşturma
                # fonksiyonu çağrılır
                accept_wrapper(key.fileobj)
            else:
                # Eğer bir client üzerinden bir veri geldiyse
                # ya da server bir veri yazıyorsa
                # bu fonksiyon tetiklenir
                # mask burada okuma mı yoksa yazma mı yapılacak
                # bilgisini tutan bir bit masktır
                service_connection(key, mask)
# Eğer bir keyboard interrup gelirse kod sonlanır
except KeyboardInterrupt:
    print("Caught keyboard interrupt, exiting")
finally:
    sel.close()


