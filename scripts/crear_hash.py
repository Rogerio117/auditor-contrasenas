import getpass

import bcrypt

password = getpass.getpass("Contraseña nueva para la app: ")
print(bcrypt.hashpw(password.encode("utf-8")[:72], bcrypt.gensalt(rounds=12)).decode())
