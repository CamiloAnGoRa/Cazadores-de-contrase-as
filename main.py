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
    def _pedir_longitud(self) -> int:
        """Tomar la longitud y convertir a entero"""

        texto = input("Longitud de la contraseña: ").strip()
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
    def _jugar_ronda(self) -> None:
        """Inicia una ronda completa"""

        longitud = self._pedir_longitud()
        contraseña = Contraseña(longitud)
        cofre = Cofre.abrir(contraseña)

        self._puntaje += cofre.puntos
        self._rondas_jugadas += 1
        self._mostrar_resultados(contraseña, cofre)

    #######################Presentacion###################
    def _mostrar_resultados(self, contraseña: Contraseña, cofre: Cofre) -> None:
        """Muestra la contraseña y el cofre obtenido"""
        print(f"Contraseña generada: {contraseña.valor}")
        if not contraseña.es_valida():
            try:
                contraseña.validar()
            except ContraseñaInvalidaError as e:
                print(f"Contraseña invalida: {', '.join(e.requisitos_fallidos)}")
        else:
            print("Contraseña válida")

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
        print("Genera contraseñas para abrir cofres y ganar puntos\n")

        seguir = True
        while seguir:
            try:
                self._jugar_ronda()
            except JuegoCazadorError as error:
                print(f"\nError: {error}\n")
            seguir = self._preguntar_continuar()

        self._mostrar_resumen()


if __name__ == "__main__":
    JuegoCazador().jugar()
