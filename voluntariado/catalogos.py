REGIONES = [
    ('Metropolitana', 'Metropolitana'),
]

COMUNAS = [
    ('Quilicura', 'Quilicura'),
    ('Santiago Centro', 'Santiago Centro'),
    ('Maipú', 'Maipú'),
    ('Pudahuel', 'Pudahuel'),
]

DIAS_SEMANA = [
    ('LUN', 'Lunes'),
    ('MAR', 'Martes'),
    ('MIE', 'Miércoles'),
    ('JUE', 'Jueves'),
    ('VIE', 'Viernes'),
    ('SAB', 'Sábado'),
    ('DOM', 'Domingo'),
]

HORARIOS = [
    ('MANANA', 'Mañana'),
    ('TARDE', 'Tarde'),
    ('NOCHE', 'Noche'),
    ('NINGUNO', 'Ninguno / Flexible'),
]

# Mapeo de weekday() de Python (0=Lunes .. 6=Domingo) a código de día
WEEKDAY_A_CODIGO = {
    0: 'LUN',
    1: 'MAR',
    2: 'MIE',
    3: 'JUE',
    4: 'VIE',
    5: 'SAB',
    6: 'DOM',
}