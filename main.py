##########################################################
##############IMPORTS#####################################
##########################################################
import random
import string
from abc import ABC, abstractmethod

##########################################################
#################Excepciones##############################
##########################################################

class JuegoCazadorError(Exception):
    """Exepciones del juego"""


class EntradaNoNumericaError(JuegoCazadorError):
    """Valores que no se pueden pasar a enteros"""

    def __init__(self, valor_ingresado: str) -> None:
        self.valor_ingresado = valor_ingresado
        super().__init__(
            f"El valor ingresado '{valor_ingresado}' no es un numero valido. Favor digitar solo digitos"
        )


class LongitudInvalidaError(JuegoCazadorError):
    """La longitud solicitada esta fuera del rango permitido"""

    def __init__(self, longitud: int, minimo: int, maximo: int) -> None:
        self.longitud = longitud
        self.minimo = minimo
        self.maximo = maximo
        super().__init__(
            f"La longitud solicitada '{longitud}' es incorrecta. Debe estar en el rango de: [{minimo}, {maximo}]"
        )


class ContraseñaInvalidaError(JuegoCazadorError):
    """La contraseña no cumple con los requisitos"""

    def __init__(self, contraseña: str, requisitos_fallidos: list[str]) -> None:
        self.contraseña = contraseña
        self.requisitos_fallidos = requisitos_fallidos
        detalle = ", ".join(requisitos_fallidos)
        super().__init__(
            f"La contraseña '{contraseña}' no cumple con los siguientes requisitos: {detalle}."
        )


##########################################################
#################Clase Contraseña#########################
##########################################################

class Contraseña:
    """Genera una contraseña aleatoria y valida el cumplimiento de requisitos."""

    mayusculas: str = string.ascii_uppercase
    minusculas: str = string.ascii_lowercase
    digitos: str = string.digits
    especiales: str = "¿¡?=)(/\"'*+-%&$#!."
    todos: str = mayusculas + minusculas + digitos + especiales

    longitud_minima: int = 8
    longitud_maxima: int = len(todos)

    def __init__(self, longitud: int) -> None:
        """Valida la longitud y genera la contraseña."""
        if not self.longitud_minima <= longitud <= self.longitud_maxima:
            raise LongitudInvalidaError(
                longitud, self.longitud_minima, self.longitud_maxima
            )
        self._longitud = longitud
        self._valor = self._generar()

    ########################Solo lectura########################

    @property
    def valor(self) -> str:
        """Texto de la contraseña generada."""
        return self._valor

    @property
    def longitud(self) -> int:
        """Longitud de la contraseña."""
        return self._longitud

    ##########################Generar###########################

    def _generar(self) -> str:
        """Muestra aleatoria sin repetir caracteres."""
        return "".join(random.sample(self.todos, self._longitud))

    ##########################Validar###########################

    def _tiene_mayuscula(self) -> bool:
        return any(c in self.mayusculas for c in self._valor)

    def _tiene_minuscula(self) -> bool:
        return any(c in self.minusculas for c in self._valor)

    def _tiene_digito(self) -> bool:
        return any(c in self.digitos for c in self._valor)

    def _tiene_especial(self) -> bool:
        return any(c in self.especiales for c in self._valor)

    def _sin_repetidos(self) -> bool:
        return len(set(self._valor)) == len(self._valor)

    def _requisitos_fallidos(self) -> list[str]:
        """Retorna los nombres de los requisitos que no se cumplen."""
        requisitos = {
            "mayúscula": self._tiene_mayuscula,
            "minúscula": self._tiene_minuscula,
            "número": self._tiene_digito,
            "carácter especial": self._tiene_especial,
            "sin caracteres repetidos": self._sin_repetidos,
        }
        return [nombre for nombre, cumple in requisitos.items() if not cumple()]

    #######################Validar####################

    def es_valida(self) -> bool:
        """Indica si la contraseña cumple todos los requisitos."""
        return not self._requisitos_fallidos()

    def validar(self) -> None:
        """Lanza ContraseñaInvalidaError si algún requisito falla."""
        fallidos = self._requisitos_fallidos()
        if fallidos:
            raise ContraseñaInvalidaError(self._valor, fallidos)

    def __str__(self) -> str:
        return self._valor

##########################################################
##################Clase Cofre#############################
##########################################################

class Cofre(ABC):
    """Contiene la información de todos los cofres con sus puntos y categoría."""

    # Cada fila: (longitud máxima del tramo, pesos Común/Raro/Legendario)
    _pesos_por_longitud: tuple[tuple[int, tuple[int, int, int]], ...] = (
        (11, (70, 25, 5)),
        (15, (40, 45, 15)),
        (80, (20, 50, 30)),
    )

    def __init__(self, nombre: str, puntos: int) -> None:
        self._nombre = nombre
        self._puntos = puntos

    ########################Solo lectura########################

    @property
    def nombre(self) -> str:
        """Tipo de cofre."""
        return self._nombre

    @property
    def puntos(self) -> int:
        """Puntos ganados o perdidos."""
        return self._puntos

    @abstractmethod
    def descripcion(self) -> str:
        """Texto descriptivo por subclase."""

    ####################Punto de decisión####################

    @classmethod
    def abrir(cls, contraseña: Contraseña) -> "Cofre":
        """Cofre según la contraseña."""
        if not contraseña.es_valida():
            return CofreMaldito()
        return cls._sortear_positivo(contraseña.longitud)

    @classmethod
    def _sortear_positivo(cls, longitud: int) -> "Cofre":
        """Elige común, raro o legendario mediante probabilidad ponderada."""
        pesos = cls._pesos_para(longitud)
        tipos = (CofreComun, CofreRaro, CofreLegendario)
        clase_elegida = random.choices(tipos, weights=pesos, k=1)[0]
        return clase_elegida()

    @classmethod
    def _pesos_para(cls, longitud: int) -> tuple[int, int, int]:
        """Encuentra el tramo de la longitud y devuelve sus pesos."""
        for limite, pesos in cls._pesos_por_longitud:
            if longitud <= limite:
                return pesos
        return cls._pesos_por_longitud[-1][1]  # Última tupla de pesos

    def __str__(self) -> str:
        signo = "+" if self._puntos > 0 else ""
        return f"{self._nombre} ({signo}{self._puntos} puntos)"


class CofreComun(Cofre):
    """Cofre básico."""

    def __init__(self) -> None:
        super().__init__("Común", 10)

    def descripcion(self) -> str:
        return "Cofre de madera, pocas monedas"


class CofreRaro(Cofre):
    """Cofre intermedio."""

    def __init__(self) -> None:
        super().__init__("Raro", 25)

    def descripcion(self) -> str:
        return "Cofre de plata, brilla a lo lejos"


class CofreLegendario(Cofre):
    """Cofre con la mayor recompensa."""

    def __init__(self) -> None:
        super().__init__("Legendario", 50)

    def descripcion(self) -> str:
        return "Cofre de oro, con piedras preciosas"


class CofreMaldito(Cofre):
    """Cofre de penalización."""

    def __init__(self) -> None:
        super().__init__("Maldito", -20)

    def descripcion(self) -> str:
        return "Cofre maldito, pierdes puntos"

    

##########################################################
#################Pruebas##################################
##########################################################

def probar_contraseña() -> None:
    print("Inicio de pruebas")

    # 1) Generación normal
    c = Contraseña(12)
    print(c.valor, c.longitud, c.es_valida())

    # 2) Sin repetidos en 1000 contraseñas
    for _ in range(1000):
        p = Contraseña(20)
        assert len(set(p.valor)) == 20
    print("Sin repetidos: OK")

    # 3) Longitud mínima y máxima
    print(Contraseña(8).longitud, Contraseña(80).longitud)

    # 4) Longitudes inválidas
    for n in (5, 81):
        try:
            Contraseña(n)
        except LongitudInvalidaError as e:
            print(e)

    # 5) validar() con una contraseña inválida
    c = Contraseña(8)
    c._valor = "abcdefgh"  # forzada solo para la prueba
    try:
        c.validar()
    except ContraseñaInvalidaError as e:
        print(e.requisitos_fallidos)

    # 6) Tasa de inválidas según la longitud
    for n in (8, 12, 20):
        invalidas = sum(not Contraseña(n).es_valida() for _ in range(5000))
        print(f"Longitud {n}: {invalidas / 5000:.1%} inválidas")

def probar_cofre() -> None:
    from collections import Counter

    # 1) La clase base no se puede instanciar
    try:
        Cofre("X", 1)
    except TypeError as e:
        print("Abstracta OK:", e)

    # 2) Cada subclase con su nombre y puntos
    for c in (CofreComun(), CofreRaro(), CofreLegendario(), CofreMaldito()):
        print(c, "-", c.descripcion())

    # 3) Contraseña inválida siempre da cofre maldito
    p = Contraseña(8)
    p._valor = "abcdefgh"  # forzada solo para la prueba
    print(Cofre.abrir(p))

    # 4) Distribución por longitud (solo contraseñas válidas)
    for n in (8, 14, 30):
        conteo = Counter()
        total = 0
        while total < 3000:
            p = Contraseña(n)
            if p.es_valida():
                conteo[Cofre.abrir(p).nombre] += 1
                total += 1
        print(f"Longitud {n}:", {k: f"{v / 3000:.0%}" for k, v in conteo.items()})

if __name__ == "__main__":
    probar_cofre()