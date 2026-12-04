##########################################################
##############IMPORTS#####################################
##########################################################
import random
import string
import sys
import tkinter as tk
from abc import ABC, abstractmethod
from collections.abc import Callable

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
            f"Escribe un número entero. Ingresaste {valor_ingresado!r}"
        )


class LongitudInvalidaError(JuegoCazadorError):
    """La longitud solicitada esta fuera del rango permitido"""

    def __init__(self, longitud: int, minimo: int, maximo: int) -> None:
        self.longitud = longitud
        self.minimo = minimo
        self.maximo = maximo
        super().__init__(
            f"La longitud {longitud} debe estar entre {minimo} y {maximo}"
        )


class ContraseñaInvalidaError(JuegoCazadorError):
    """La contraseña no cumple con los requisitos"""

    def __init__(self, contraseña: str, requisitos_fallidos: list[str]) -> None:
        self.contraseña = contraseña
        self.requisitos_fallidos = requisitos_fallidos
        detalle = ", ".join(requisitos_fallidos)
        super().__init__(
            f"La contraseña {contraseña!r} no cumple con los siguientes requisitos: {detalle}"
        )


##########################################################
#################Clase Contraseña#########################
##########################################################

class Contraseña:
    """Genera una contraseña aleatoria y valida los requisitos"""

    mayusculas: str = string.ascii_uppercase
    minusculas: str = string.ascii_lowercase
    digitos: str = string.digits
    especiales: str = "¿¡?=)(/\"'*+-%&$#!."
    todos: str = mayusculas + minusculas + digitos + especiales

    longitud_minima: int = 8
    longitud_maxima: int = len(todos)

    def __init__(self, valor: str) -> None:
        """Guarda el texto escrito por el jugador o generado aleatoriamente"""
        self._longitud = len(valor)
        self._valor = valor

    ########################Solo lectura########################

    @property
    def valor(self) -> str:
        """Texto de la contraseña"""
        return self._valor

    @property
    def longitud(self) -> int:
        """Longitud de la contraseña"""
        return self._longitud

    ##########################Generar###########################

    @classmethod
    def _generar(cls, longitud: int, azar: random.SystemRandom) -> str:
        """Muestra aleatoria sin repetir caracteres."""
        return "".join(azar.sample(cls.todos, longitud))

    @classmethod
    def generar(cls, longitud: int) -> "Contraseña":
        """Genera una contraseña valida con la longitud solicitada"""
        if not cls.longitud_minima <= longitud <= cls.longitud_maxima:
            raise LongitudInvalidaError(
                longitud, cls.longitud_minima, cls.longitud_maxima
            )

        azar = random.SystemRandom()
        #Las muestras incompletas se descartan sin fijar el orden de los grupos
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
        """Retorna los nombres de los requisitos que no se cumplen"""
        requisitos = {
            f"tener entre {self.longitud_minima} y {self.longitud_maxima} caracteres": (
                self._longitud_valida
            ),
            "usar solo letras de A a Z, digitos y simbolos permitidos": self._caracteres_permitidos,
            "incluir una mayuscula": self._tiene_mayuscula,
            "incluir una minuscula": self._tiene_minuscula,
            "incluir un numero": self._tiene_digito,
            "incluir un caracter especial permitido": self._tiene_especial,
            "evitar caracteres repetidos": self._sin_repetidos,
        }
        return [nombre for nombre, cumple in requisitos.items() if not cumple()]

    #######################Validar####################

    def es_valida(self) -> bool:
        """Indica si la contraseña cumple todos los requisitos"""
        return not self._requisitos_fallidos()

    def validar(self) -> None:
        """Lanza ContraseñaInvalidaError si algún requisito falla"""
        fallidos = self._requisitos_fallidos()
        if fallidos:
            raise ContraseñaInvalidaError(self._valor, fallidos)

    def __str__(self) -> str:
        return self._valor

##########################################################
##################Clase Cofre#############################
##########################################################

class Cofre(ABC):
    """Contiene la informacion de todos los cofres con sus puntos y categoria"""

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
        """Tipo de cofre"""
        return self._nombre

    @property
    def puntos(self) -> int:
        """Puntos ganados o perdidos"""
        return self._puntos

    @abstractmethod
    def descripcion(self) -> str:
        """Texto descriptivo por subclase"""

    ####################Punto de decisión####################

    @classmethod
    def abrir(cls, contraseña: Contraseña) -> "Cofre":
        """Valida la contraseña antes de sortear un cofre positivo"""
        contraseña.validar()
        return cls._sortear_positivo(contraseña.longitud)

    @classmethod
    def _sortear_positivo(cls, longitud: int) -> "Cofre":
        """Elige comun, raro o legendario mediante probabilidad ponderada"""
        pesos = cls._pesos_para(longitud)
        tipos = (CofreComun, CofreRaro, CofreLegendario)
        clase_elegida = random.choices(tipos, weights=pesos, k=1)[0]
        return clase_elegida()

    @classmethod
    def _pesos_para(cls, longitud: int) -> tuple[int, int, int]:
        """Encuentra el tramo de la longitud y devuelve sus pesos"""
        for limite, pesos in cls._pesos_por_longitud:
            if longitud <= limite:
                return pesos
        return cls._pesos_por_longitud[-1][1]  #ultima tupla de pesos

    def __str__(self) -> str:
        signo = "+" if self._puntos > 0 else ""
        return f"{self._nombre} ({signo}{self._puntos} puntos)"


class CofreComun(Cofre):
    """Cofre básico."""

    def __init__(self) -> None:
        super().__init__("Comun", 10)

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
        texto = input(f"Longitud de la contraseña ({minimo}–{maximo}): ")
        return self.convertir_longitud(texto)
        
    @staticmethod
    def convertir_longitud(texto: str) -> int:
        """Interpreta la longitud ingresada desde la consola o la ventana"""
        texto = texto.strip()
        if "_" in texto:
            raise EntradaNoNumericaError(texto)
        try:
            return int(texto)
        except ValueError:
            raise EntradaNoNumericaError(texto) from None

    def _preguntar_continuar(self) -> bool:
        """Pregunta si continua jugando. Repite hasta recibir s o n"""
        while True:
            respuesta = input("¿Quiere seguir jugando? (s/n): ").strip().lower()
            if respuesta in ("s", "si", "sí"):
                return True
            if respuesta in ("n", "no"):
                return False
            print("Respuesta no valida. Escribe 's' para si o 'n' para no")

    ###################Logica#############################
    def _jugar_ronda(self, opcion: str) -> None:
        """Inicia una ronda completa"""

        if opcion == "1":
            # Los espacios tambien se validan tal como los escribe el jugador.
            contraseña = Contraseña(input("Escribe tu contraseña: "))
            origen = "ingresada"
        else:
            longitud = self._pedir_longitud()
            contraseña = Contraseña.generar(longitud)
            origen = "generada"

        cofre, requisitos_fallidos = self.resolver_ronda(contraseña)
        self._mostrar_resultados(contraseña, cofre, origen, requisitos_fallidos)

    def resolver_ronda(self, contraseña: Contraseña) -> tuple[Cofre, list[str]]:
        """Resuelve una ronda y actualiza el puntaje para ambas interfaces."""
        requisitos_fallidos = []
        try:
            cofre = Cofre.abrir(contraseña)
        except ContraseñaInvalidaError as error:
            cofre = CofreMaldito()
            requisitos_fallidos = error.requisitos_fallidos

        self._puntaje += cofre.puntos
        self._rondas_jugadas += 1
        return cofre, requisitos_fallidos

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
            print(f"Contraseña invalida. Requisitos pendientes: {detalle}.")
        else:
            print("Contraseña valida")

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
        print("Escribe o genera contraseñas para abrir cofres y ganar puntos")
        minimo = Contraseña.longitud_minima
        maximo = Contraseña.longitud_maxima
        print(f"Usa entre {minimo} y {maximo} caracteres sin repetir")
        print("Incluye una mayuscula (A-Z), una minuscula (a-z), un digito (0-9) y un simbolo: ")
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
                    #Un error al pedir la longitud regresa al menu sin contar una ronda
                    print(f"\nError: {error}\n")
                    continue
                seguir = self._preguntar_continuar()
        except (EOFError, KeyboardInterrupt):
            print("\nPartida interrumpida")

        self._mostrar_resumen()

##########################################################
################Clase InterfazCazador#####################
##########################################################

class InterfazCazador:
    """Presenta el juego en una ventana y delega cada ronda a JuegoCazador"""

    FONDO = "#13151C"
    PANEL = "#1D202A"
    CAMPO = "#141720"
    BORDE = "#373D4E"
    TEXTO = "#F8F4EB"
    SECUNDARIO = "#BCC4D2"
    ORO = "#F2C66D"
    VERDE = "#98E1A9"
    ERROR = "#FFAEA8"

    _colores_cofre = {
        "Comun": "#E2B186",
        "Raro": "#99CFFD",
        "Legendario": ORO,
        "Maldito": ERROR,
    }

    def __init__(self, ventana: tk.Tk) -> None:
        self.ventana = ventana
        self.juego = JuegoCazador()
        self.contraseña = tk.StringVar(ventana)
        self.longitud = tk.StringVar(ventana, value="12")
        self.puntaje = tk.StringVar(ventana, value="0")
        self.rondas = tk.StringVar(ventana, value="0")

        ventana.title("Cazador de contraseñas")
        ventana.configure(bg=self.FONDO)
        ventana.geometry("1020x680")
        ventana.minsize(900, 650)
        ventana.protocol("WM_DELETE_WINDOW", self._salir)
        self._crear_vista()
        self.entrada_contraseña.focus_set()

    #######################Presentacion###################

    def _crear_vista(self) -> None:
        base = tk.Frame(self.ventana, bg=self.FONDO)
        base.pack(fill="both", expand=True, padx=28, pady=20)

        cabecera = tk.Frame(base, bg=self.FONDO)
        cabecera.pack(fill="x", pady=(0, 18))
        titulo = tk.Frame(cabecera, bg=self.FONDO)
        titulo.pack(side="left", fill="x", expand=True)
        tk.Label(
            titulo, text="Cazador de contraseñas", font=("Georgia", 26, "bold"),
            bg=self.FONDO, fg=self.TEXTO, anchor="w",
        ).pack(fill="x")
        tk.Label(
            titulo, text="Escribe o genera una contraseña de juego para abrir un cofre",
            font=("Segoe UI", 11), bg=self.FONDO, fg=self.SECUNDARIO, anchor="w",
        ).pack(fill="x", pady=(4, 0))

        for nombre, valor in (("Puntaje", self.puntaje), ("Rondas", self.rondas)):
            contador = tk.Frame(cabecera, bg=self.PANEL, padx=16, pady=5)
            contador.pack(side="left", padx=(0, 8))
            tk.Label(
                contador, textvariable=valor, anchor="w", font=("Segoe UI", 16, "bold"),
                bg=self.PANEL, fg=self.ORO,
            ).pack(fill="x")
            tk.Label(
                contador, text=nombre, anchor="w", font=("Segoe UI", 10),
                bg=self.PANEL, fg=self.SECUNDARIO,
            ).pack(fill="x")
        self._boton(cabecera, "Salir", self._salir).pack(side="right", padx=(4, 0))

        contenido = tk.Frame(base, bg=self.FONDO)
        contenido.pack(fill="both", expand=True)
        contenido.columnconfigure(0, weight=6, uniform="paneles")
        contenido.columnconfigure(1, weight=4, uniform="paneles")
        contenido.rowconfigure(0, weight=1)

        formulario = tk.Frame(contenido, bg=self.PANEL, padx=22, pady=16)
        formulario.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self._crear_formulario(formulario)

        resultados = tk.Frame(contenido, bg=self.PANEL, padx=22, pady=19)
        resultados.grid(row=0, column=1, sticky="nsew")
        self._crear_resultados(resultados)

    def _etiqueta(self, contenedor: tk.Frame, texto: str, titulo: bool = False) -> tk.Label:
        return tk.Label(
            contenedor, text=texto, anchor="w", justify="left", bg=self.PANEL,
            fg=self.TEXTO if titulo else self.SECUNDARIO,
            font=("Segoe UI", 13, "bold") if titulo else ("Segoe UI", 10),
        )

    def _boton(
        self, contenedor: tk.Frame, texto: str, accion: Callable[[], None], principal: bool = False
    ) -> tk.Button:
        fondo = self.ORO if principal else self.BORDE
        texto_color = self.FONDO if principal else self.TEXTO
        return tk.Button(
            contenedor, text=texto, command=accion, cursor="hand2", takefocus=True,
            bg=fondo, fg=texto_color, activebackground="#FFE0A0" if principal else "#4A5266",
            activeforeground=texto_color, font=("Segoe UI", 10, "bold"), padx=13, pady=7,
            relief="flat", bd=0, highlightthickness=1, highlightbackground=fondo,
            highlightcolor=self.ORO if not principal else self.TEXTO,
        )

    def _entrada(self, contenedor: tk.Frame, valor: tk.StringVar, ancho: int) -> tk.Entry:
        return tk.Entry(
            contenedor, textvariable=valor, width=ancho, font=("Consolas", 12),
            bg=self.CAMPO, fg=self.TEXTO, insertbackground=self.TEXTO,
            selectbackground=self.ORO, selectforeground=self.FONDO, exportselection=False,
            relief="flat", bd=8, highlightthickness=1, highlightbackground=self.BORDE,
            highlightcolor=self.ORO,
        )

    def _crear_formulario(self, formulario: tk.Frame) -> None:
        self._etiqueta(formulario, "Tu contraseña", titulo=True).pack(fill="x", pady=(0, 10))
        intento = tk.Frame(formulario, bg=self.PANEL)
        intento.pack(fill="x")
        self.entrada_contraseña = self._entrada(intento, self.contraseña, 10)
        self.entrada_contraseña.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entrada_contraseña.bind("<Return>", self._intentar)
        self._boton(intento, "Abrir cofre", self._intentar, principal=True).pack(side="right")

        self._etiqueta(formulario, "Generador", titulo=True).pack(fill="x", pady=(14, 6))
        generador = tk.Frame(formulario, bg=self.PANEL)
        generador.pack(fill="x")
        minimo = Contraseña.longitud_minima
        maximo = Contraseña.longitud_maxima
        self._etiqueta(generador, f"Longitud ({minimo}–{maximo})").pack(side="left", padx=(0, 10))
        self.entrada_longitud = self._entrada(generador, self.longitud, 4)
        self.entrada_longitud.pack(side="left", padx=(0, 8))
        self.entrada_longitud.bind("<Return>", self._generar)
        self._boton(generador, "Generar y abrir", self._generar).pack(side="left")

        tk.Frame(formulario, bg=self.BORDE, height=1).pack(fill="x", pady=12)
        self._etiqueta(formulario, "Reglas", titulo=True).pack(fill="x", pady=(0, 4))
        reglas = (
            f"{minimo}–{maximo} caracteres, sin repetir\n"
            "Incluye una mayuscula (A-Z), una minuscula (a-z),\n"
            "un digito (0-9) y un simbolo permitido."
        )
        self._etiqueta(formulario, reglas).pack(fill="x")
        tk.Label(
            formulario, text=Contraseña.especiales, anchor="w", font=("Consolas", 11),
            bg=self.PANEL, fg=self.ORO,
        ).pack(fill="x", pady=(4, 0))

        tk.Frame(formulario, bg=self.BORDE, height=1).pack(fill="x", pady=11)
        self.mensaje = self._etiqueta(formulario, "")
        self.mensaje.configure(wraplength=400, anchor="nw")
        self.mensaje.pack(fill="both", expand=True)

    def _crear_resultados(self, resultados: tk.Frame) -> None:
        self._etiqueta(resultados, "Último cofre", titulo=True).pack(fill="x")
        self.lienzo = tk.Canvas(resultados, bg=self.PANEL, width=252, height=150, bd=0, highlightthickness=0)
        self.lienzo.pack(pady=(10, 5))
        self._dibujar_cofre()

        self.nombre_cofre = tk.Label(
            resultados, text="Cofre cerrado", bg=self.PANEL, fg=self.TEXTO,
            font=("Georgia", 20, "bold"),
        )
        self.nombre_cofre.pack()
        self.puntos_cofre = tk.Label(
            resultados, bg=self.PANEL, font=("Segoe UI", 12, "bold"),
        )
        self.puntos_cofre.pack()
        self.detalle_cofre = self._etiqueta(resultados, "Aqui veras el resultado de la ronda")
        self.detalle_cofre.configure(anchor="center", justify="center", wraplength=260)
        self.detalle_cofre.pack(fill="x", pady=(5, 14))

        premios = tk.Frame(resultados, bg=self.PANEL)
        premios.pack(side="bottom", fill="x")
        tk.Frame(premios, bg=self.BORDE, height=1).pack(fill="x", pady=(0, 12))
        self._etiqueta(premios, "Puntos por cofre", titulo=True).pack(fill="x", pady=(0, 5))
        for tipo in (CofreComun, CofreRaro, CofreLegendario, CofreMaldito):
            cofre = tipo()
            fila = tk.Frame(premios, bg=self.PANEL)
            fila.pack(fill="x")
            self._etiqueta(fila, cofre.nombre).pack(side="left")
            self._etiqueta(fila, f"{cofre.puntos:+d}").pack(side="right")

    def _dibujar_cofre(self, nombre: str = "") -> None:
        """Dibuja el cofre cerrado al inicio y abierto con el color del premio"""
        lienzo = self.lienzo
        color = self._colores_cofre.get(nombre, self.ORO)
        lienzo.delete("all")
        lienzo.create_oval(31, 116, 226, 146, fill=self.CAMPO, outline="")

        if nombre:
            lienzo.create_polygon(42, 58, 59, 24, 185, 24, 203, 58, fill="#2B3040", outline=color, width=2)
            lienzo.create_line(53, 53, 64, 31, 180, 31, 192, 53, fill=color, width=2)
            lienzo.create_polygon(43, 84, 68, 62, 207, 62, 181, 84, fill="#11141B", outline=color, width=2)
            for x, y in ((77, 53), (138, 47), (160, 69), (113, 70)):
                lienzo.create_polygon(x, y - 5, x + 4, y, x, y + 5, x - 4, y, fill=color)
        else:
            lienzo.create_polygon(43, 84, 52, 61, 69, 46, 191, 46, 207, 62, 181, 84, fill="#3F3440", outline=color, width=2)
            lienzo.create_line(49, 71, 188, 71, 203, 60, fill=color, width=2)

        lienzo.create_polygon(181, 84, 207, 62, 207, 106, 181, 131, fill="#2B3040", outline=color, width=2)
        lienzo.create_rectangle(43, 84, 181, 131, fill="#3F3440", outline=color, width=2)
        lienzo.create_line(49, 119, 175, 119, fill=color, width=2)
        lienzo.create_rectangle(103, 80, 121, 109, fill=color, outline=color)
        lienzo.create_oval(109, 92, 115, 98, fill=self.CAMPO, outline="")

    ###################Logica#############################

    def _intentar(self, evento=None) -> None:
        """Usa el texto tal como lo escribio el jugador"""
        self._resolver(Contraseña(self.contraseña.get()))
        self.entrada_contraseña.focus_set()
        self.entrada_contraseña.selection_range(0, tk.END)

    def _generar(self, evento=None) -> None:
        try:
            longitud = self.juego.convertir_longitud(self.longitud.get())
            contraseña = Contraseña.generar(longitud)
        except (EntradaNoNumericaError, LongitudInvalidaError) as error:
            self.mensaje.configure(text=str(error), fg=self.ERROR)
            self.entrada_longitud.focus_set()
            self.entrada_longitud.selection_range(0, tk.END)
            return

        self.contraseña.set(contraseña.valor)
        self.entrada_contraseña.selection_clear()
        self.entrada_contraseña.icursor(0)
        self.entrada_contraseña.xview_moveto(0)
        self._resolver(contraseña)

    def _resolver(self, contraseña: Contraseña) -> None:
        cofre, requisitos_fallidos = self.juego.resolver_ronda(contraseña)
        self.puntaje.set(str(self.juego.puntaje))
        self.rondas.set(str(self.juego.rondas_jugadas))
        color = self._colores_cofre[cofre.nombre]
        self.nombre_cofre.configure(text=cofre.nombre, fg=color)
        self.puntos_cofre.configure(text=f"{cofre.puntos:+d} puntos", fg=color)
        self.detalle_cofre.configure(text=cofre.descripcion())
        self._dibujar_cofre(cofre.nombre)

        if requisitos_fallidos:
            detalle = "\n".join(f"• {requisito.capitalize()}" for requisito in requisitos_fallidos)
            self.mensaje.configure(text=f"Contraseña invalida\n{detalle}", fg=self.ERROR)
        else:
            self.mensaje.configure(text="Contraseña valida", fg=self.VERDE)

    def _salir(self) -> None:
        self.ventana.destroy()
if __name__ == "__main__":
    if "--consola" in sys.argv[1:]:
        JuegoCazador().jugar()
    else:
        ventana = tk.Tk()
        juego = InterfazCazador(ventana)
        ventana.mainloop()