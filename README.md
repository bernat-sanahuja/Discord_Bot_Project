# Discord_Bot_Project

Proyecto personal creado con fines de aprendizaje y como parte de mi portfolio. No está pensado para uso público.

Es un bot de Discord que da la bienvenida a los usuarios, modera enlaces automáticamente y responde a las menciones usando IA.

## Funciones

- **Bienvenidas:** envía un mensaje cuando entra un usuario nuevo (excluye bots).
- **Moderación de enlaces:** detecta enlaces maliciosos (phishing, encuestas, invitaciones a otros servidores) y los borra. Avisa al canal de administradores con un embed que incluye el mensaje original y un análisis del enlace hecho con IA, para que sepan de qué se trata.
- **Respuestas con IA:** al mencionar al bot, responde como un miembro más del servidor. Si le preguntan por las normas, comprueba si se están incumpliendo.
- **Límite de uso:** cada usuario puede hacer 10 peticiones a la IA por hora (configurable).
- **Logs:** registro de actividad (`logs/log_bot.txt`) y de todos los enlaces enviados (`logs/log_enlaces.txt`).

## ¿Qué problema resuelve?

En muchos servidores de Discord los moderadores no siempre están disponibles, hay usuarios que incumplen las normas y otros que tienen dudas sobre ellas. Con este bot pueden preguntarle si un acto cumple o incumple las normas, ya que tiene acceso a ellas y a su contexto.

Además, hay usuarios que entran con intenciones maliciosas y envían enlaces de spam, phishing o estafas. El bot tiene acceso a un JSON con más de 37.000 enlaces maliciosos conocidos. Cuando alguien envía un enlace, comprueba si coincide con alguno de la lista, lo bloquea automáticamente y avisa a los moderadores en un canal privado.

## Ejemplos

**Usuario preguntando por las normas:**

<img width="1606" height="687" alt="reglas_servidor" src="https://github.com/user-attachments/assets/3fb6ece6-f762-408e-8c73-45526f5996ad" />


**Canal general, con un usuario que ha enviado un enlace no permitido:**

<img width="1224" height="153" alt="foto_general" src="https://github.com/user-attachments/assets/499be69f-c2ea-4e72-8d9e-3207c777b77f" />


**Canal de administradores:**

<img width="822" height="1141" alt="foto_admins" src="https://github.com/user-attachments/assets/4449d7c3-6206-47bd-ac84-8c507bac806d" />
