import hashlib
import hmac
import secrets


class Usuario:
    _SCRYPT_N = 2**14
    _SCRYPT_R = 8
    _SCRYPT_P = 1
    _LONGITUD_SALT = 16
    _LONGITUD_HASH = 32

    def __init__(self, id: int, nombre: str, password_hash: str) -> None:
        self.id = id
        self.nombre = nombre
        self.password_hash = password_hash

    @classmethod
    def crearConContrasena(cls, nombre: str, contrasena: str) -> "Usuario":
        if not isinstance(nombre, str):
            raise TypeError("El nombre de usuario debe ser texto")
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre de usuario no puede estar vacío")
        if len(nombre) > 150:
            raise ValueError("El nombre de usuario no puede exceder 150 caracteres")
        if not isinstance(contrasena, str):
            raise TypeError("La contraseña debe ser texto")
        if len(contrasena) < 12:
            raise ValueError("La contraseña debe tener al menos 12 caracteres")
        if len(contrasena) > 1024:
            raise ValueError("La contraseña no puede exceder 1024 caracteres")

        salt = secrets.token_bytes(cls._LONGITUD_SALT)
        digest = hashlib.scrypt(
            contrasena.encode("utf-8"),
            salt=salt,
            n=cls._SCRYPT_N,
            r=cls._SCRYPT_R,
            p=cls._SCRYPT_P,
            dklen=cls._LONGITUD_HASH,
        )
        password_hash = (
            f"scrypt${cls._SCRYPT_N}${cls._SCRYPT_R}${cls._SCRYPT_P}"
            f"${salt.hex()}${digest.hex()}"
        )
        return cls(0, nombre, password_hash)

    def verificarContrasena(self, contrasena: str) -> bool:
        if not isinstance(contrasena, str) or len(contrasena) > 1024:
            return False
        try:
            algoritmo, n, r, p, salt_hex, digest_hex = self.password_hash.split("$")
            salt = bytes.fromhex(salt_hex)
            digest_esperado = bytes.fromhex(digest_hex)
            if (
                algoritmo != "scrypt"
                or int(n) != self._SCRYPT_N
                or int(r) != self._SCRYPT_R
                or int(p) != self._SCRYPT_P
                or len(salt) != self._LONGITUD_SALT
                or len(digest_esperado) != self._LONGITUD_HASH
            ):
                return False
        except (AttributeError, ValueError):
            return False

        digest = hashlib.scrypt(
            contrasena.encode("utf-8"),
            salt=salt,
            n=self._SCRYPT_N,
            r=self._SCRYPT_R,
            p=self._SCRYPT_P,
            dklen=self._LONGITUD_HASH,
        )
        return hmac.compare_digest(digest, digest_esperado)
