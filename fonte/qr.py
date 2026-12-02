"""QR da apresentação publicada (usado na capa do PDF).

Rodar: python3 fonte/qr.py   (precisa do pacote qrcode, que está no site-packages do usuário; não use -I)
"""
import pathlib

import qrcode

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LINK = 'https://projetos.75lab.com.br/ngv-homologacao-75lab/'
(RAIZ / 'assets' / 'qr').mkdir(parents=True, exist_ok=True)
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=16, border=2)
q.add_data(LINK)
q.make(fit=True)
q.make_image(fill_color='#050505', back_color='#F2F1E9').save(RAIZ / 'assets' / 'qr' / 'deck.png')
print('ok', LINK)
