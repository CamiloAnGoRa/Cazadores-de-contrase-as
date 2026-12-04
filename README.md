# Cazadores-de-contraseñas

´´´

Excepciones
    EntradaNoNumericaError
    LongitudInvalidaError
    ContraseñaInvalidaError

´´´ 

Ninguna excepcion imprime mensajes por pantalla. Lo unico que realizan es el transporte del error y los datos que tienen asociados.
El mensaje que le llega al usuario corresponde a la clase JuegoCazador

---

### ´JuegoCazadorError´

Esta es la clase base para el manejo de las exepciones del juego. Sin atributos solo es heradada de Exception.
Permite la captura de cualquier error propio del juego sin atrapar errores ajenos, como un ´TypeError´que se cause en los fallos de la logica del desarrollo

--- 

### ´EntradaNoNumericaError´

Es ejecutada en el momento en que el jugador registra un valor el cual no corresponde a un digito. Es heredada de ´JuegoCazadorError´

---

### ´LongitudInvalidaError´

Se ejecuta en el momento en que la longitud que el usuario registra se encuentra por fuera del rango establecido como minimo o como maximo 8-80
El minimo y el maximo se reciben como parametros para que la excepcion no dependa de la clase Contraseña y de esta manera evitar una dependencia circular 

--- 

### ContraseñaInvalidaError

Ejecutada en el momento en el que la contraseña no cumpla con los requisitos obligatorios (mayuscula, minuscula, numero, caracter especial, sin caracteres repetidos)

### Clase Contraseña 

Genera una contraseña aleatoria y valida que cumpla con los requisitos

Cuenta con las siguientes constantes:
mayusculas - string.ascii_uppercase
minusculas - string.ascii_lowercase
digitos - string.digits
especiales - `¿¡?=)(/"'*+-%&$#!.`
todos - mayusculas + minusculas + digitos + especiales
longitud_minima - 8
longitud_maxima - len(todos) (80)

### Atributos de instancia

longitud - int - Longitud valida de la contraseña
_valor - str - Texto de la contraseña generada

### Propiedades (solo lectura)

valor - El texto de la contraseña
longitud - La cantidad de carateres 

### Metodos
__init__(valor) - publico
generar(longitud) - publico - Genera una contraseña valida con la longitud indicada
_generar(longitud, azar) - privado
_longitud_valida() - privado
_caracteres_permitidos() - privado
_tiene_mayuscula() - privado
_tiene_minuscula() - privado
_tiene_digito() - privado
_tiene_especial() - privado
_sin_repetidos() - privado
_requisitos_fallidos() - privado
_es_valida() - publico
validar() - publico
__str__() - especial

### Clase cofre y las subclases 
Tiene la funcion de representar un cofre y decidir que cofre corresponde a una contraseña. No tiene conocimineto del puntaje acumulado, tampoco conoce al usuario

### Jerarquia 

Cofre (clase)
- ConfreComun       10 puntos
- CofreRaro         25 puntos
- CofreLegendario   50 puntos
- CofreMaldito     -20 puntos

### Clase base Cofre(ABC)

Atributo de clase 
_pesos_por_longitd

**Atributos de la instancia**

_nombre
_puntos

**Porpiedades (solo lectura)**
nombre
puntos

**Metodos**
__init__
descripcion()
abrir(contraseña)
_sortear_positivo(longitud)
_sortear_positivo(longitud)
_pesos_para(longitud)
__str__()

### Subclases
CofreComun
CofreRaro
CofreLegendario
CofreMaldito

En este caso cada subclase solo define su constructor y su implementacion de descripcion()

### Reglas de probabilidades
Longitud    comun   raro    legendario
8 a 11      70%       25%       5%
12 a 15     40%       45%       15%
16 a 80     20%       50%       30%

### Clase JuegoCazador

Administra el puntaje y las rondas. La consola y la interfaz grafica usan esta clase para resolver cada intento.

### Atributos de instancia

- `_puntaje` - int - Puntos acumulados
- `_rondas_jugadas` - int - Cantidad de intentos que recibieron un cofre

### Propiedades (solo lectura)

- `puntaje` - Devuelve los puntos acumulados
- `rondas_jugadas` - Devuelve la cantidad de rondas jugadas

### Metodos

- `__init__()` - Inicia el puntaje y las rondas en cero
- `convertir_longitud(texto)` - Convierte la longitud a entero o lanza `EntradaNoNumericaError`
- `resolver_ronda(contraseña)` - Pide el cofre a `Cofre.abrir()`. Si la contraseña es invalida asigna el Maldito (-20). Actualiza el puntaje y las rondas y devuelve el cofre y los requisitos fallidos
- `_jugar_ronda(opcion)` - Lee o genera la contraseña en consola, resuelve el intento y muestra el resultado
- `jugar()` - Controla el menu de consola, las rondas y la salida. Se usa con `python main.py --consola`

### Clase InterfazCazador

Muestra el juego en una ventana de Tkinter. Permite escribir o generar una contraseña y muestra el cofre obtenido, el puntaje, las rondas y los errores. Se abre con `python main.py`.

### Atributos de instancia

- `ventana` - Tk - Ventana principal del juego
- `juego` - JuegoCazador - Instancia que resuelve los intentos
- `contraseña` y `longitud` - StringVar - Valores de los campos de entrada
- `puntaje` y `rondas` - StringVar - Valores que muestra la ventana

### Metodos

- `__init__(ventana)` - Configura la ventana e inicia la partida
- `_crear_vista()` - Organiza los campos, botones y resultados
- `_intentar()` - Envia la contraseña escrita al pulsar **Abrir cofre**
- `_generar()` - Genera y juega una contraseña al pulsar **Generar y abrir**. Si la longitud es invalida muestra el error antes de iniciar la ronda
- `_resolver(contraseña)` - Usa `JuegoCazador.resolver_ronda()` y actualiza el resultado en pantalla
- `_dibujar_cofre(nombre)` - Dibuja el cofre cerrado al inicio o abierto segun el resultado
- `_salir()` - Cierra la ventana


