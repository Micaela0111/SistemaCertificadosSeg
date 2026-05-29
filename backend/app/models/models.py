from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from bson import ObjectId


# CONFIGURACIÓN COMPATIBLE PARA MANEJAR OBJECTID DE MONGODB EN PYDANTIC

class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, handler=None):
        if not isinstance(v, (ObjectId, str)):
            raise ValueError("ID de MongoDB inválido")
        return str(v)

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.json_or_python_schema(
            json_schema=core_schema.str_schema(),
            python_schema=core_schema.change_context_schema(
                core_schema.str_schema(),
                cls.validate
            )
        )



# SUBDOCUMENTO: RESPUESTAS DEL CUESTIONARIO DIGITAL DE AUTOEVALUACIÓN
class SchemaRespuestaTest(BaseModel):
    pregunta_id: int
    pregunta_texto: str
    respuesta_usuario: str
    puntaje_obtenido: int


# =====================================================================
# COLECCIÓN 1: EMPRESAS (Clientes / PYMEs en Registro)
# =====================================================================
class EmpresaModel(BaseModel):
    # ID mapeado desde _id de MongoDB
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    
    # Datos generales obligatorios de la empresa
    razon_social: str = Field(..., example="Clínica del Sur S.R.L.")
    nit: str = Field(..., example="1020304050")
    rubro: str = Field(..., example="Salud")  # Salud, Educación, Comercio, etc.
    correo: EmailStr = Field(..., example="contacto@clinica.bo")
    telefono: str = Field(..., example="71234567")
    
    # Datos de control lógico y negocio híbrido
    respuestas_test: List[SchemaRespuestaTest] = Field(default=[])
    score_riesgo: int = Field(default=0)  # Puntuación matemática (0 - 100)
    estado_certificacion: str = Field(default="EN PROCESO")  # EN PROCESO, VERIFICADO, RECHAZADO
    nivel_plan: str = Field(default="BRONCE")  # BRONCE, PLATA, ORO
    
    # MEDIDAS DE DISEÑO DE INGENIERÍA: Rutas de archivos estáticos (imágenes/PDFs)
    # React llamará a estas URLs para renderizar el Sello QR en tiempo real
    ruta_sello_qr: Optional[str] = Field(default=None, example="/static/qrs/qr_1020304050.webp")
    ruta_certificado_pdf: Optional[str] = Field(default=None, example="/static/certificados/cert_1020304050.pdf")
    
    # Trazabilidad de tiempos
    fecha_registro: datetime = Field(default_factory=datetime.utcnow)
    fecha_ultima_inspeccion: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# =====================================================================
# COLECCIÓN 2: TÉCNICOS (Personal de Campo para Mitigación)
# =====================================================================
class TecnicoModel(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    nombre_completo: str = Field(..., example="Jose Ignacio Ramos")
    ci: str = Field(..., example="8765432 LP")
    correo: EmailStr = Field(..., example="j.ramos@pixelandino.bo")
    telefono: str = Field(..., example="61234567")
    activo: bool = Field(default=True)
    rol: str = Field(default="TECNICO_CAMPO")  # TECNICO_CAMPO, ADMINISTRADOR

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# =====================================================================
# COLECCIÓN 3: ÓRDENES DE SERVICIO (Bitácora Operativa de Campo)
# =====================================================================
class OrdenServicioModel(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    empresa_id: str = Field(..., description="ID de la empresa asociada (String)")
    tecnico_id: Optional[str] = Field(default=None, description="ID del técnico asignado (String)")
    
    fecha_programada: datetime
    fecha_ejecucion: Optional[datetime] = None
    estado_orden: str = Field(default="PENDIENTE")  # PENDIENTE, EN_SITIO, COMPLETADA, CANCELADA
    
    # Checklist exigido en las auditorías de los laboratorios (Parchado en Sitio)
    checklist_mitigacion: List[dict] = Field(default=[
        {"control": "Instalación y Forzado de Certificado SSL/TLS", "estado": "PENDIENTE"},
        {"control": "Cierre perimetral de puertos y configuración de Firewall local", "estado": "PENDIENTE"},
        {"control": "Aislamiento lógico de Red Wi-Fi corporativa (Admin vs Invitados)", "estado": "PENDIENTE"},
        {"control": "Implementación de políticas de Backup automatizado local/nube", "estado": "PENDIENTE"}
    ])
    
    observaciones_tecnicas: Optional[str] = Field(default=None)
    
    # Ruta estática por si el técnico de campo captura una foto como evidencia del servidor o router
    ruta_evidencia_foto: Optional[str] = Field(default=None, example="/static/evidencias/ev_orden_01.webp")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}