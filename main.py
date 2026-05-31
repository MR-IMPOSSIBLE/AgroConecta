import os
import json
from fastapi import FastAPI, Form
from twilio.twiml.messaging_response import MessagingResponse
from supabase import create_client, Client
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# 1. Cargar las credenciales del archivo .env
load_dotenv()

app = FastAPI()

# 2. Inicializar la conexión con Supabase
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(supabase_url, supabase_key)

# 3. Inicializar la Inteligencia Artificial (LangChain)
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def procesar_con_ia(mensaje: str, perfil_usuario: dict):
    """Analiza el mensaje de WhatsApp y decide qué hacer usando IA."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "Eres el asistente inteligente de AgroDirecto AI. Tu objetivo es conectar productores y consumidores.\n"
            "Datos actuales del usuario: {perfil}\n\n"
            "Analiza el mensaje del usuario y responde estrictamente en formato JSON con la siguiente estructura:\n"
            "{{\n"
            "  \"actualizar_rol\": \"productor\" o \"consumidor\" o null,\n"
            "  \"registrar_producto\": true o false,\n"
            "  \"datos_producto\": {{\n"
            "     \"producto\": \"nombre del producto o null\",\n"
            "     \"cantidad\": \"cantidad o null\",\n"
            "     \"precio\": \"precio o null\"\n"
            "  }},\n"
            "  \"respuesta_whatsapp\": \"Un mensaje amigable en español respondiendo al usuario.\"\n"
            "}}\n"
            "Si faltan datos para registrar el producto (como la cantidad o el precio), no lo registres (false) y pídelos amigablemente."
        )),
        ("human", "{texto}")
    ])

    chain = prompt | llm
    resultado = chain.invoke({"perfil": json.dumps(perfil_usuario), "texto": mensaje})
    
    try:
        return json.loads(resultado.content)
    except:
        return {
            "actualizar_rol": None,
            "registrar_producto": False,
            "datos_producto": {},
            "respuesta_whatsapp": "Recibido. ¿Me podrías dar más detalles de lo que necesitas?"
        }

# 4. El Endpoint que escuchará a Twilio (WhatsApp)
@app.post("/whatsapp")
async def whatsapp_webhook(From: str = Form(...), Body: str = Form(...)):
    usuario_whatsapp = From
    mensaje_usuario = Body.strip()

    # Buscar si el usuario ya existe en la base de datos
    user_query = supabase.table("usuarios").select("*").eq("whatsapp_id", usuario_whatsapp).execute()
    
    if len(user_query.data) == 0:
        # Si es nuevo, lo registramos
        supabase.table("usuarios").insert({"whatsapp_id": usuario_whatsapp}).execute()
        respuesta_bot = "¡Hola! Bienvenido a AgroDirecto AI. ¿Eres un Productor agrícola o un Consumidor/Restaurante?"
    else:
        # Si ya existe, la IA analiza su mensaje
        datos_usuario = user_query.data[0]
        ia_resultado = procesar_con_ia(mensaje_usuario, datos_usuario)
        
        # Actualizar rol si la IA lo detectó
        if ia_resultado.get("actualizar_rol"):
            supabase.table("usuarios").update({"rol": ia_resultado["actualizar_rol"]}).eq("whatsapp_id", usuario_whatsapp).execute()
            
        # Registrar producto en el inventario si aplica
        if ia_resultado.get("registrar_producto") and datos_usuario.get("rol") == "productor":
            prod_info = ia_resultado["datos_producto"]
            supabase.table("inventario").insert({
                "whatsapp_id": usuario_whatsapp,
                "producto": prod_info.get("producto"),
                "cantidad": prod_info.get("cantidad"),
                "precio": prod_info.get("precio")
            }).execute()
            
        respuesta_bot = ia_resultado.get("respuesta_whatsapp")

    # Responder a Twilio para que envíe el mensaje por WhatsApp
    twilio_response = MessagingResponse()
    twilio_response.message(respuesta_bot)
    return twilio_response

# 5. El Endpoint para tu función de Refresh (Cronjob)
@app.post("/refresh")
async def ejecutar_refresh():
    productos = supabase.table("inventario").select("*").execute()
    print(f"[CRON] Datos actualizados. Total productos en sistema: {len(productos.data)}")
    return {"status": "success", "total": len(productos.data)}