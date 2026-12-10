import json
import time

import discord
from discord.ext import commands

from config import BASE_DIR
from ids import ROLES_EXENTOS_LIMITE_IA, USUARIOS_EXENTOS_LIMITE_IA
from utils.ia import preguntar_ia
from utils.logger import log

SISTEMA = (
    "Eres el Bot del servidor, eres un moderador más, si alguien te menciona y te pregunta por las reglas, respondele si es correcto o las está incumpliendo. "
    "Si no te pregunta por las normas, responde con normalidad, como un amigo y un usuario más del servidor."
)

# Las normas se leen tal cual del txt para que la IA pueda comprobar si se incumplen
TEXTO_NORMAS = (BASE_DIR / "normas.txt").read_text(encoding="utf-8")

RUTA_PETICIONES = BASE_DIR / "peticiones_ia.json"
LIMITE = 10  # peticiones
VENTANA = 3600  # 1 hora para que se restablezca


def leer_peticiones():
    try:
        # utf-8-sig aguanta el BOM si el archivo se ha editado con Notepad
        return json.loads(RUTA_PETICIONES.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}


class InteraccionIA(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # Devuelve 0 si puede preguntar, o los minutos que le faltan para poder
    def minutos_bloqueado(self, member: discord.Member) -> int:
        roles = {rol.id for rol in getattr(member, "roles", [])}
        if member.id in USUARIOS_EXENTOS_LIMITE_IA or not roles.isdisjoint(ROLES_EXENTOS_LIMITE_IA):
            return 0

        ahora = time.time()
        peticiones = leer_peticiones()
        clave = str(member.id)
        recientes = []
        for marca in peticiones.get(clave, []):
            if ahora - marca < VENTANA:
                recientes.append(marca)

        # Si la cantidad de peticiones es igual o supera el límite, devolvemos la cantidad de minutos que faltan 
        if len(recientes) >= LIMITE:
            return int((recientes[0] + VENTANA - ahora) // 60) + 1

        # La hora cuenta desde la primera petición, no desde la décima
        recientes.append(ahora)
        peticiones[clave] = recientes
        RUTA_PETICIONES.write_text(json.dumps(peticiones, indent=2), encoding="utf-8")
        return 0

    # Responde cuando mencionan al bot
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or self.bot.user not in message.mentions:
            return

        pregunta = message.content.replace(f"<@{self.bot.user.id}>", "").replace(f"<@!{self.bot.user.id}>", "").strip()
        if not pregunta:
            return

        minutos = self.minutos_bloqueado(message.author)
        if minutos:
            log(f"{message.author} ha superado el limite de peticiones a la IA, le faltan {minutos} min")
            await message.reply(f"Has llegado al límite de {LIMITE} peticiones por hora. Prueba otra vez en {minutos} min.")
            return

        async with message.channel.typing():
            try:
                respuesta = await preguntar_ia(pregunta, f"{SISTEMA}\n\nNormas del servidor:\n{TEXTO_NORMAS}")
            except Exception as e:
                log(f"Error al consultar la IA: {e}")
                await message.reply("Ahora mismo no puedo responderte, inténtalo más tarde.")
                return

        await message.reply(respuesta[:2000])


async def setup(bot: commands.Bot):
    await bot.add_cog(InteraccionIA(bot))
