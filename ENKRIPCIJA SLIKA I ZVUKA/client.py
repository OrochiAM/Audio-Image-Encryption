import tkinter as tk
from tkinter import filedialog, messagebox
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
import socket
import os

AES_KEY = b'16BajtniKljuc123'
PWD = b'tajnasifra'

def pad(data):
    return data + b'\0' * (AES.block_size - len(data) % AES.block_size)

def encrypt_image_aes(image_path):
    with open(image_path, 'rb') as f:
        data = pad(f.read())

    iv = get_random_bytes(AES.block_size)
    cipher = AES.new(AES_KEY, AES.MODE_EAX, iv)
    encrypted = iv + cipher.encrypt(data)

    return encrypted

def generate_rsa_keys():
    key = RSA.generate(2048)
    with open("private.pem", "wb") as f:
        f.write(key.export_key(passphrase=PWD))
    with open("public.pem", "wb") as f:
        f.write(key.publickey().export_key())

def encrypt_audio_rsa(audio_path, pub_key_path="public.pem"):
    with open(pub_key_path, 'rb') as f:
        public_key = RSA.import_key(f.read())
    cipher_rsa = PKCS1_OAEP.new(public_key)

    with open(audio_path, 'rb') as f:
        data = f.read()

    encrypted = cipher_rsa.encrypt(data[:200])
    
    return encrypted

def send_file_to_server(filetype, data, server_ip="127.0.0.1", port=9999):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((server_ip, port))
        s.sendall(filetype.encode())
        s.recv(10)  
        s.sendall(str(len(data)).encode())
        s.recv(10)
        s.sendall(data)

generate_rsa_keys()

class Aplikacija:
    def __init__(self, root):
        self.root = root
        self.root.title("Slanje Fajlova.")
        self.root.geometry("200x100") 

        tk.Button(root, text="Posalji Sliku (AES)", command=self.encrypt_send_image).pack(pady=5)
        tk.Button(root, text="Posalji Audio (RSA)", command=self.encrypt_send_audio).pack(pady=5)

    def encrypt_send_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if file_path:
            encrypted_data = encrypt_image_aes(file_path)
            send_file_to_server('aes', encrypted_data)
            messagebox.showinfo("Dobro je.", "Sifrovana slika poslata.")

    def encrypt_send_audio(self):
        file_path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav;*.mp3")])
        if file_path:
            encrypted_data = encrypt_audio_rsa(file_path)
            send_file_to_server('rsa', encrypted_data)
            messagebox.showinfo("Dobro je.", "Sifrovan zvuk poslat.")
        

if __name__ == "__main__":
    root = tk.Tk()
    app = Aplikacija(root)
    root.mainloop()
