import socket
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
import traceback

HOST = '127.0.0.1'
PORT = 9999

AES_KEY = b'16BajtniKljuc123'
PWD = b'tajnasifra'

def izbaci(data):
    return data.rstrip(b'\0')

def decrypt_image_aes(data):
    iv = data[:AES.block_size]
    cipher = AES.new(AES_KEY, AES.MODE_EAX, iv)
    decrypted = cipher.decrypt(data[AES.block_size:])
    decrypted = izbaci(decrypted)
    out_path = "desifrovana-slika.png"
    with open(out_path, 'wb') as f:
        f.write(decrypted)
    print(f"Slika Desifrovana i Sacuvana u: {out_path}")

def decrypt_audio_rsa(data, priv_key_path="private.pem"):
    with open(priv_key_path, 'rb') as f:
        private_key = RSA.import_key(f.read(), PWD)
    cipher = PKCS1_OAEP.new(private_key)
    decrypted = cipher.decrypt(data)
    out_path = "desifrovan-audio.wav"
    with open(out_path, 'wb') as f:
        f.write(decrypted)
    print(f"Zvuk Dekriptovan i sacuvan u: {out_path}")

def receive_file(conn):
    filetype_raw = conn.recv(1024)
    if not filetype_raw:
        print("Prazno, prekid.")
        return False

    filetype = filetype_raw.decode().strip()

    conn.sendall(b'ACK1')

    size_raw = conn.recv(1024)
    if not size_raw:
        print("Prazno, prekid.")
        return False

    size = int(size_raw.decode().strip())
    conn.sendall(b'ACK2')

    data = b''
    while len(data) < size:
        packet = conn.recv(4096)
        if not packet:
            print("Prazno, prekid.")
            return False
        data += packet

    if filetype == "aes":
        decrypt_image_aes(data)
    elif filetype == "rsa":
        decrypt_audio_rsa(data)

    return True

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Server listening {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"Konektovan {addr}")
                while True:
                    if not receive_file(conn):
                        print("Prekid primanja fajlova, zatvaram konekciju.")
                        break             

if __name__ == "__main__":
    start_server()
