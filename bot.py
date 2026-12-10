import asyncio

import discord
from discord.ext import commands, tasks

from config import TOKEN
from ids import ID_CANAL_BIENVENIDAS, SERVIDORES_PERMITIDOS
from utils.logger import log, separador

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True


class MyBot(commands.Bot):
    def __init__(self, *, intents: discord.Intents):
        super().__init__(command_prefix="!", intents=intents, help_command=None)
        self.allowed_guilds = SERVIDORES_PERMITIDOS  # El meu server

    async def setup_hook(self):
        await self.tree.sync()
        log("Arbol de comandos sincronizado correctamente")

    async def on_ready(self):
        await self.change_presence(activity=discord.Game(name="Protegiendo el reino"))
        log(f"Sesión iniciada como {self.user}")
        separador()

        # PER SI L'HAN INVITAT A ALTRES SERVERS
        for guild in self.guilds:
            if guild.id not in self.allowed_guilds:
                await expulsar_guild(guild)

    # AL UNIR-SE A UN SERVIDOR
    async def on_guild_join(self, guild):
        if guild.id not in self.allowed_guilds:
            await expulsar_guild(guild)

    # QUAN ENTRA UN USUARI NOU
    async def on_member_join(self, member: discord.Member):
        if member.bot:
            return

        # Canal de bienvenidas de ids.py o, si no hay, el canal del sistema del servidor
        canal = member.guild.get_channel(ID_CANAL_BIENVENIDAS) if ID_CANAL_BIENVENIDAS else member.guild.system_channel
        if canal is None:
            log(f"Bienvenida no enviada: el servidor {member.guild.name} no tiene canal de bienvenidas ni canal del sistema configurado")
            return

        try:
            await canal.send(f"Bienvenid@ {member.mention}! Espero que estés a gusto en el servidor")
        except discord.Forbidden:
            log(f"Bienvenida no enviada: no tengo permiso para escribir en #{canal.name} del servidor {member.guild.name}")
            return

        log(f"{member} ha entrado al servidor {member.guild.name}")


async def expulsar_guild(guild):
    log(f"Han invitado el bot a un server no autorizado llamado {guild.name} con id {guild.id}, saliendo del servidor...")

    try:
        for canal in guild.text_channels:
            await canal.edit(name=f"🩸{canal.name}")
            await canal.send("Quien te ha dado permiso para añadirme? ☠️☠️☠️")
        log(f"Nombres de los canales cambiados y mensajes enviados en el servidor {guild.name}")
    except:
        log(f"Error al cambiar los nombres de los canales en el servidor {guild.name}, quizas no le han dado permisos de Administrador")
        try:
            for canal in guild.text_channels:
                await canal.send("Quien te ha dado permiso para añadirme? ☠️☠️☠️")
            log(f"Mensajes enviados en todos los canales {guild.name}")
        except:
            log(f"Error al enviar los mensajes en los canales de {guild.name}")
    finally:
        try:
            await guild.leave()
            log(f"Servidor {guild.name} abandonado con exito")
        except Exception as e:
            log(f"No se ha podido abandonar el servidor {guild.name}, causa: [{e}]")


bot = MyBot(intents=intents)


async def main():
    async with bot:
        await bot.load_extension("cogs.interaccion_ia")
        await bot.load_extension("cogs.moderacion_enlaces")
        await bot.start(TOKEN)


asyncio.run(main())
