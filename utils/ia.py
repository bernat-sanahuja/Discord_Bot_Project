from openai import AsyncOpenAI

from config import DEEPSEEK_API_KEY, MODELO_IA

# Si falta la clave lo dejamos en None para que el bot arranque igualmente
cliente = AsyncOpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com") if DEEPSEEK_API_KEY else None


async def preguntar_ia(pregunta: str, sistema: str) -> str:
    if cliente is None:
        raise RuntimeError("Falta DEEPSEEK_API_KEY en el .env")

    respuesta = await cliente.chat.completions.create(
        model=MODELO_IA,
        messages=[
            {"role": "system", "content": sistema},
            {"role": "user", "content": pregunta},
        ],
        # Desactivamos el modo "thinking" para que conteste rápido
        extra_body={"thinking": {"type": "disabled"}},
    )
    return respuesta.choices[0].message.content
