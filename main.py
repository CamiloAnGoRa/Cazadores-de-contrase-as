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
            f"Escribe un número entero. Ingresaste {valor_ingresado!r}."
        )


class LongitudInvalidaError(JuegoCazadorError):
    """La longitud solicitada esta fuera del rango permitido"""

    def __init__(self, longitud: int, minimo: int, maximo: int) -> None:
        self.longitud = longitud
        self.minimo = minimo
        self.maximo = maximo
        super().__init__(
            f"La longitud {longitud} debe estar entre {minimo} y {maximo}."
        )


class ContraseñaInvalidaError(JuegoCazadorError):
    """La contraseña no cumple con los requisitos"""

    def __init__(self, contraseña: str, requisitos_fallidos: list[str]) -> None:
        self.contraseña = contraseña
        self.requisitos_fallidos = requisitos_fallidos
        detalle = ", ".join(requisitos_fallidos)
        super().__init__(
            f"La contraseña {contraseña!r} no cumple con los siguientes requisitos: {detalle}."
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

    def __init__(self, valor: str) -> None:
        """Guarda el texto escrito por el jugador o producido por el generador."""
        self._longitud = len(valor)
        self._valor = valor

    ########################Solo lectura########################

    @property
    def valor(self) -> str:
        """Texto de la contraseña."""
        return self._valor

    @property
    def longitud(self) -> int:
        """Longitud de la contraseña."""
        return self._longitud

    ##########################Generar###########################

    @classmethod
    def _generar(cls, longitud: int, azar: random.SystemRandom) -> str:
        """Muestra aleatoria sin repetir caracteres."""
        return "".join(azar.sample(cls.todos, longitud))

    @classmethod
    def generar(cls, longitud: int) -> "Contraseña":
        """Genera una contraseña válida con la longitud solicitada."""
        if not cls.longitud_minima <= longitud <= cls.longitud_maxima:
            raise LongitudInvalidaError(
                longitud, cls.longitud_minima, cls.longitud_maxima
            )

        azar = random.SystemRandom()
        # Las muestras incompletas se descartan sin fijar el orden de los grupos.
        while True:
            contraseña = cls(cls._generar(longitud, azar))
            if contraseña.es_valida():
                return contraseña

    ##########################Validar###########################

    def _longitud_valida(self) -> bool:
        return self.longitud_minima <= self._longitud <= self.longitud_maxima

    def _caracteres_permitidos(self) -> bool:
        return all(c in self.todos for c in self._valor)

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
            f"tener entre {self.longitud_minima} y {self.longitud_maxima} caracteres": (
                self._longitud_valida
            ),
            "usar solo letras de A a Z, dígitos y símbolos permitidos": self._caracteres_permitidos,
            "incluir una mayúscula": self._tiene_mayuscula,
            "incluir una minúscula": self._tiene_minuscula,
            "incluir un número": self._tiene_digito,
            "incluir un carácter especial permitido": self._tiene_especial,
            "evitar caracteres repetidos": self._sin_repetidos,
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
        """Valida la contraseña antes de sortear un cofre positivo."""
        contraseña.validar()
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
################Clase JuegoCazador########################
##########################################################
class JuegoCazador:
    """Control de puntajes, flujo y excepciones"""

    def __init__(self) -> None:
        self._puntaje = 0
        self._rondas_jugadas = 0

    ########################Solo lectura##################
    @property
    def puntaje(self) -> int:
        """Puntaje acumulado"""
        return self._puntaje

    @property
    def rondas_jugadas(self) -> int:
        """Cantidad de rondas jugadas"""
        return self._rondas_jugadas

    ####################Recoleccion de datos##############
    def _pedir_opcion(self) -> str:
        """Permite escribir, generar o salir desde el menú."""
        while True:
            print("1. Escribir mi contraseña")
            print("2. Generar una contraseña al azar")
            print("3. Salir")
            opcion = input("Elige una opción (1/2/3): ").strip()
            if opcion in ("1", "2", "3"):
                return opcion
            print("Selecciona 1, 2 o 3.\n")

    def _pedir_longitud(self) -> int:
        """Tomar la longitud y convertir a entero"""

        minimo = Contraseña.longitud_minima
        maximo = Contraseña.longitud_maxima
        texto = input(f"Longitud de la contraseña ({minimo}–{maximo}): ").strip()
        if "_" in texto:
            raise EntradaNoNumericaError(texto)
        try:
            return int(texto)
        except ValueError:
            raise EntradaNoNumericaError(texto) from None

    def _preguntar_continuar(self) -> bool:
        """Pregunta si continua jugando. Repite hasta recibir s o n."""
        while True:
            respuesta = input("¿Quiere seguir jugando? (s/n): ").strip().lower()
            if respuesta in ("s", "si", "sí"):
                return True
            if respuesta in ("n", "no"):
                return False
            print("Respuesta no valida. Escribe 's' para si o 'n' para no.")

    ###################Logica#############################
    def _jugar_ronda(self, opcion: str) -> None:
        """Inicia una ronda completa"""

        if opcion == "1":
            # Los espacios también se validan tal como los escribe el jugador.
            contraseña = Contraseña(input("Escribe tu contraseña: "))
            origen = "ingresada"
        else:
            longitud = self._pedir_longitud()
            contraseña = Contraseña.generar(longitud)
            origen = "generada"

        requisitos_fallidos = []
        try:
            cofre = Cofre.abrir(contraseña)
        except ContraseñaInvalidaError as error:
            cofre = CofreMaldito()
            requisitos_fallidos = error.requisitos_fallidos

        self._puntaje += cofre.puntos
        self._rondas_jugadas += 1
        self._mostrar_resultados(contraseña, cofre, origen, requisitos_fallidos)

    #######################Presentacion###################
    def _mostrar_resultados(
        self,
        contraseña: Contraseña,
        cofre: Cofre,
        origen: str,
        requisitos_fallidos: list[str],
    ) -> None:
        """Muestra la contraseña y el cofre obtenido"""
        valor_visible = repr(contraseña.valor) if requisitos_fallidos else contraseña.valor
        print(f"\nContraseña {origen}: {valor_visible}")
        if requisitos_fallidos:
            detalle = ", ".join(requisitos_fallidos)
            print(f"Contraseña inválida. Requisitos pendientes: {detalle}.")
        else:
            print("Contraseña válida.")

        print(f"Cofre obtenido: {cofre}")
        print(f" {cofre.descripcion()}")
        print(f"Puntaje acumulado: {self._puntaje}\n")

    def _mostrar_resumen(self) -> None:
        """Muestra el resumen final del juego"""
        print("=" * 40)
        print("FIN DEL JUEGO")
        print(f"Rondas jugadas: {self._rondas_jugadas}")
        print(f"Puntaje final: {self._puntaje}")
        print("=" * 40)


    ########################Bucle principal###############
    def jugar(self) -> None:
        """Permite jugar varias rondas"""
        print("=== CAZADOR DE CONTRASEÑAS ===")
        print("Escribe o genera contraseñas para abrir cofres y ganar puntos.")
        minimo = Contraseña.longitud_minima
        maximo = Contraseña.longitud_maxima
        print(f"Usa entre {minimo} y {maximo} caracteres sin repetir.")
        print("Incluye una mayúscula (A-Z), una minúscula (a-z), un dígito (0-9) y un símbolo:")
        print(f"{Contraseña.especiales}\n")

        try:
            seguir = True
            while seguir:
                opcion = self._pedir_opcion()
                if opcion == "3":
                    break
                try:
                    self._jugar_ronda(opcion)
                except JuegoCazadorError as error:
                    # Un error al pedir la longitud regresa al menú sin contar una ronda.
                    print(f"\nError: {error}\n")
                    continue
                seguir = self._preguntar_continuar()
        except (EOFError, KeyboardInterrupt):
            print("\nPartida interrumpida.")

        self._mostrar_resumen()


if __name__ == "__main__":
    JuegoCazador().jugar()
