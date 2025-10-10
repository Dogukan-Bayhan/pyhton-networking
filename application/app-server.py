import socket
import selectors
import sys

import libserver



def accept_wrapper(sock):
    conn, addr = sock.accept()
    print(f"Accepted connection from {addr}")

    conn.setblocking(False)

    message = libserver.Message(sel, conn, addr)
    sel.register(conn, selectors.EVENT_READ, data=message)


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

sel = selectors.DefaultSelector()

HOST, PORT = sys.argv[1], int(sys.argv[2])

lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
lsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

lsock.bind((HOST,PORT))
lsock.listen()

print(f"Listenin on {(HOST, PORT)}")
lsock.setblocking(False)

sel.register(lsock, selectors.EVENT_READ, data=None)

try:
    while True:
        events = sel.select(timeout=None)
        for key, mask in events:
            if key.data is None:
                # Eğer bir accept olayı tetiklenirse
                # event key içerisinde bir veri yoktur
                # Bundan dolayı yeni bir connection oluşturma
                # fonksiyonu çağrılır
                accept_wrapper(key.fileobj)
            else:
                message = key.data
                try:
                    message.process_events(mask)
                except Exception:
                    print(
                        f"Main: Error: Exception for {message.addr}:\n"
                    )
                    message.close()

except KeyboardInterrupt:
    print("Caught keyboard interrupt, exiting")
finally:
    sel.close
