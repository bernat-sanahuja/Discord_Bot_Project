# Copia este archivo como ids.py y rellena los IDs de tu servidor.
# Con el modo desarrollador de Discord activado: clic derecho sobre el
# servidor, rol, usuario o canal > "Copiar ID".

# Servidores donde se permite el bot
SERVER_BOTS = 100000000000000001
SERVER_REALM = 100000000000000002

SERVIDORES_PERMITIDOS = [SERVER_BOTS, SERVER_REALM]
######################################################################################

# Usuarios
ME = 200000000000000001

# Roles
ARCONTE = 300000000000000001
GUARDIAN_ABISMO = 300000000000000002
ADMINISTRADORES = 300000000000000003

######################################################################################

# Usuarios que se saltan la revisión de enlaces
IDS_USUARIOS_EXENTOS_REVISION_ENLACES = set()


# Roles que se saltan la revisión de enlaces
IDS_ROLES_EXENTOS_REVISION_ENLACES = {ADMINISTRADORES}


# Usuarios que se saltan el límite de peticiones de IA

USUARIOS_EXENTOS_LIMITE_IA = set()

# Roles que se saltan el límite de peticiones de IA

ROLES_EXENTOS_LIMITE_IA = {ADMINISTRADORES}


# Canal privado donde se avisa de los mensajes borrados
ID_CANAL_SOLO_ADMINS = 400000000000000001

# Roles que se mencionan en el aviso de los mensajes borrados
ROLES_ADMINISTRADORES = {ARCONTE, GUARDIAN_ABISMO, ADMINISTRADORES}

# Canal de bienvenidas (si se deja en None se usa el canal del sistema del servidor)
ID_CANAL_BIENVENIDAS = None
