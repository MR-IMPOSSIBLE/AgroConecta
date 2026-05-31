# AgroConecta AI 🚜🌾

**AgroConecta AI** es una plataforma diseñada para conectar a productores agrícolas de áreas rurales directamente con consumidores y restaurantes, mejorando su poder de negociación mediante un bot de WhatsApp inteligente.

## 🚀 Características principales

- **Interfaz amigable por WhatsApp:** Diseñado especialmente para la gente del campo que utiliza WhatsApp como su principal herramienta digital.
- **Registro automatizado:** Los productores pueden registrar sus productos, cantidades y precios conversando con el bot de forma natural.
- **Base de datos en tiempo real:** Conexión directa con Supabase para la gestión de usuarios e inventarios.

## 🛠️ Arquitectura y Tecnologías

- **Backend:** FastAPI (Python)
- **Base de Datos:** Supabase (PostgreSQL)
- **Inteligencia Artificial:** OpenAI API (GPT-4o-mini) con LangChain y validación estricta mediante Pydantic.
- **Mensajería:** Twilio WhatsApp API
- **Túnel de desarrollo:** Pinggy

## 💻 Cómo ejecutar el proyecto localmente

1. Clonar el repositorio.
2. Crear un entorno virtual e instalar las dependencias:
   ```bash
   pip install fastapi uvicorn supabase python-dotenv langchain-openai pydantic twilio
   ```
