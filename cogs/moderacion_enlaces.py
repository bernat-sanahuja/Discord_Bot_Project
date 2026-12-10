import json
import re
from urllib.parse import urlparse

import discord
from discord.ext import commands

from config import BASE_DIR
from ids import ID_CANAL_SOLO_ADMINS, IDS_ROLES_EXENTOS_REVISION_ENLACES, IDS_USUARIOS_EXENTOS_REVISION_ENLACES, ROLES_ADMINISTRADORES
from utils.ia import preguntar_ia
from utils.logger import log_enlaces

SISTEMA_ENLACES = (
    "Eres un moderador de un servidor de Discord. Te pasan un enlace y tienes que decir qué es, "
    "sin abrirlo, solo por el texto: phishing, encuesta, sorteo, acortador, web normal..., nada más, no tienes que indicar que hacer con él, ni que deberian borrar el mensaje, solo tienes que explicar a los moderadores qué es el enlace, como mucho 2 líneas, de manera breve y en español. "
    "Las encuestas y los sorteos son spam y están prohibidos en el servidor, así que identificalo como spam. "
)

BLOQUEADOS = json.loads((BASE_DIR / "enlaces_bloqueados.json").read_text(encoding="utf-8"))["dominios_bloqueados"]

# Los separamos en dominios y rutas para buscar rápido
DOMINIOS_BLOQUEADOS = {entrada for entrada in BLOQUEADOS if "/" not in entrada}
RUTAS_BLOQUEADAS = {}
for entrada in BLOQUEADOS:
    if "/" in entrada:
        dominio, ruta = entrada.split("/", 1)
        RUTAS_BLOQUEADAS.setdefault(dominio, []).append("/" + ruta)

# Coge tanto https://... como dominios sueltos (forms.gle/abc)
ENLACE = re.compile(r"(?:https?://)?(?:[\w-]+\.)+[a-z]{2,}(?::\d+)?(?:/[^\s<>]*)?", re.IGNORECASE)

# Invitaciones a otros servidores de Discord
DOMINIOS_INVITACION = {"discord.gg", "dsc.gg"}


def es_invitacion(host: str, ruta: str) -> bool:
    if host in DOMINIOS_INVITACION or any(host.endswith("." + dominio) for dominio in DOMINIOS_INVITACION):
        return True

    return host in ("discord.com", "discordapp.com") and ruta.startswith("/invite/")


def esta_bloqueado(enlace: str) -> bool:
    partes = urlparse(enlace if "://" in enlace else "http://" + enlace)
    host = (partes.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]

    if es_invitacion(host, partes.path.lower()):
        return True

    # Comprobamos el dominio y todos sus padres: sub.forms.gle -> forms.gle
    etiquetas = host.split(".")
    for i in range(len(etiquetas)):
        dominio = ".".join(etiquetas[i:])
        if dominio in DOMINIOS_BLOQUEADOS:
            return True
        for ruta in RUTAS_BLOQUEADAS.get(dominio, []):
            if partes.path.lower().startswith(ruta):
                return True
    return False


class ModeracionEnlaces(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # Solo se ignoran los mensajes del propio bot; los de otros bots sí se revisan
        if message.author.id == self.bot.user.id:
            return

        enlaces = ENLACE.findall(message.content)
        roles = {rol.id for rol in getattr(message.author, "roles", [])}
        exento = (
            message.author.id in IDS_USUARIOS_EXENTOS_REVISION_ENLACES
            or not roles.isdisjoint(IDS_ROLES_EXENTOS_REVISION_ENLACES)
        )
        bloqueados = [enlace for enlace in enlaces if esta_bloqueado(enlace)]

        # Cada enlace queda apuntado, se bloquee o no
        for enlace in enlaces:
            se_bloquea = enlace in bloqueados and not exento
            log_enlaces(f"El usuario {message.author} ha enviado este enlace: {enlace}. | {'Se ha bloqueado' if se_bloquea else 'No se ha bloqueado'}")

        if exento or not bloqueados:
            return

        try:
            await message.delete()
        except discord.HTTPException:
            log_enlaces(f"No he podido borrar el mensaje de {message.author} en {message.channel}, falta el permiso de Gestionar mensajes")
            return

        await message.channel.send(f"{message.author.mention}: No está permitido el spam o los enlaces sospechosos en el servidor. Esto será revisado por un moderador.")

        canal_admins = self.bot.get_channel(ID_CANAL_SOLO_ADMINS)
        if canal_admins:
            analisis = await self.analizar_enlaces(bloqueados)
            await canal_admins.send(embed=self.crear_embed(message, analisis))

        log_enlaces(f"Enlace bloqueado. Mensaje de {message.author} en {message.channel}: {message.content}")

    # La IA dice qué parece cada enlace, para que los admins sepan a qué se enfrentan
    async def analizar_enlaces(self, enlaces: list[str]) -> str:
        partes = []
        for enlace in enlaces:
            try:
                explicacion = await preguntar_ia(f"Analiza este enlace: {enlace}", SISTEMA_ENLACES)
            except Exception as e:
                log_enlaces(f"No he podido analizar el enlace {enlace}: {e}")
                continue

            partes.append(f"{enlace}\n{explicacion}")

        return "\n\n".join(partes)

    # El aviso a los admins va en un único embed, con el mensaje y el análisis separados
    def crear_embed(self, message: discord.Message, analisis: str) -> discord.Embed:
        descripcion = (
            f"El usuario {message.author.mention} ha enviado este mensaje y lo he borrado:\n\n"
            f"{discord.utils.escape_mentions(message.content)}"
        )

        # Solo mencionamos los roles que existen en este servidor; un ID borrado
        # se veria como "@rol desconocido"
        menciones = " ".join(
            f"<@&{rol.id}>"
            for rol in (message.guild.get_role(rol_id) for rol_id in ROLES_ADMINISTRADORES if message.guild)
            if rol is not None
        )
        if menciones:
            descripcion = f"{menciones}\n\n{descripcion}"

        if analisis:
            descripcion += f"\n\n━━━━━━━━━━━━━━━━━━━━\n**Análisis de la IA:**\n{analisis}"

        return discord.Embed(
            title="Mensaje borrado por enlace bloqueado",
            description=descripcion[:4000],
            color=discord.Color.red(),
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(ModeracionEnlaces(bot))
