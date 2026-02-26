"""
Capa de Presentación (API REST) — LavenderTunes.

Define endpoints CRUD, modelos Pydantic y funciones helper.
Documentación automática disponible en /docs (Swagger UI).
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Annotated

from app.database import (
    fetch_all_canciones,
    fetch_cancion_by_id,
    insert_cancion,
    update_cancion,
    delete_cancion,
)

app = FastAPI(
    title="LavenderTunes API",
    version="1.0.0",
    description="API REST para gestión de un catálogo de canciones — LavenderTunes"
)


# ========================
# Modelos Pydantic
# ========================

class CancionBase(BaseModel):
    """Modelo base con validaciones compartidas para Canción."""
    titulo: Annotated[str, Field(min_length=1, max_length=200)]
    artista: Annotated[str, Field(min_length=1, max_length=200)]
    album: Optional[Annotated[str, Field(max_length=200)]] = None
    genero: Annotated[str, Field(min_length=1, max_length=100)]
    duracion: int = Field(gt=0, description="Duración en segundos")

    @field_validator('titulo', 'artista', 'genero')
    @classmethod
    def validar_campos_texto(cls, v: str) -> str:
        """Valida que los campos de texto no estén vacíos tras hacer strip."""
        if not v or not v.strip():
            raise ValueError('El campo no puede estar vacío')
        return v.strip()

    @field_validator('album')
    @classmethod
    def validar_album(cls, v: Optional[str]) -> Optional[str]:
        """Valida y limpia el campo álbum (opcional)."""
        if v is None or v.strip() == '':
            return None
        return v.strip()


class CancionDB(BaseModel):
    """Modelo para lectura desde BD (sin validaciones estrictas)."""
    id_cancion: int
    titulo: str
    artista: str
    album: Optional[str] = None
    genero: str
    duracion: int


class CancionCreate(CancionBase):
    """Modelo para crear nueva canción (sin ID)."""
    pass


class CancionUpdate(CancionBase):
    """Modelo para actualizar canción (sin ID)."""
    pass


class Cancion(CancionBase):
    """Modelo completo de Canción (con ID y validaciones)."""
    id_cancion: int


# ========================
# Funciones Helper
# ========================

def map_rows_to_canciones(rows: List[dict]) -> List[CancionDB]:
    """
    Convierte las filas del SELECT * FROM cancion (dict)
    en objetos CancionDB.
    """
    canciones_db = []
    for row in rows:
        cancion_data = dict(row)
        cancion = CancionDB(**cancion_data)
        canciones_db.append(cancion)
    return canciones_db


# ========================
# Endpoints
# ========================

@app.get("/", include_in_schema=False)
def root():
    """Redirige a la documentación Swagger UI."""
    return RedirectResponse(url="/docs")


@app.get("/ping")
def ping():
    """Endpoint de prueba (health check)."""
    return {"message": "pong"}


@app.get("/canciones", response_model=List[Cancion])
def listar_canciones():
    """
    Devuelve la lista de todas las canciones desde la base de datos.

    - Obtiene datos raw de MySQL
    - Mapea a CancionDB (conversión de tipos)
    - Retorna lista de Canciones validadas con Pydantic
    """
    rows = fetch_all_canciones()
    canciones_db = map_rows_to_canciones(rows)
    return canciones_db


@app.get("/canciones/{cancion_id}", response_model=Cancion)
def obtener_cancion(cancion_id: int):
    """
    Devuelve una canción específica por su ID.

    - Retorna la Canción o lanza HTTPException 404 si no existe
    """
    row = fetch_cancion_by_id(cancion_id)

    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Canción con ID {cancion_id} no encontrada"
        )

    canciones_db = map_rows_to_canciones([row])
    return canciones_db[0]


@app.post("/canciones", response_model=Cancion, status_code=201)
def crear_cancion(cancion: CancionCreate):
    """
    Crea una nueva canción en la base de datos.

    - Valida datos con Pydantic (CancionCreate)
    - Inserta en MySQL
    - Retorna la canción creada con su ID asignado
    """
    nuevo_id = insert_cancion(
        titulo=cancion.titulo,
        artista=cancion.artista,
        album=cancion.album,
        genero=cancion.genero,
        duracion=cancion.duracion
    )

    if not nuevo_id or nuevo_id == 0:
        raise HTTPException(
            status_code=500,
            detail="Error al insertar la canción en la base de datos"
        )

    row = fetch_cancion_by_id(nuevo_id)

    if not row:
        raise HTTPException(
            status_code=500,
            detail="Error al recuperar la canción recién creada"
        )

    canciones_db = map_rows_to_canciones([row])
    return canciones_db[0]


@app.put("/canciones/{cancion_id}", response_model=Cancion)
def actualizar_cancion(cancion_id: int, cancion: CancionUpdate):
    """
    Actualiza una canción existente en la base de datos.

    - Valida que la canción existe (404 si no)
    - Valida datos con Pydantic (CancionUpdate)
    - Actualiza en MySQL
    - Retorna la canción actualizada
    """
    row_existente = fetch_cancion_by_id(cancion_id)

    if not row_existente:
        raise HTTPException(
            status_code=404,
            detail=f"Canción con ID {cancion_id} no encontrada"
        )

    actualizado = update_cancion(
        cancion_id=cancion_id,
        titulo=cancion.titulo,
        artista=cancion.artista,
        album=cancion.album,
        genero=cancion.genero,
        duracion=cancion.duracion
    )

    if not actualizado:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar la canción en la base de datos"
        )

    row_actualizado = fetch_cancion_by_id(cancion_id)

    if not row_actualizado:
        raise HTTPException(
            status_code=500,
            detail="Error al recuperar la canción actualizada"
        )

    canciones_db = map_rows_to_canciones([row_actualizado])
    return canciones_db[0]


@app.delete("/canciones/{cancion_id}", status_code=200)
def eliminar_cancion(cancion_id: int):
    """
    Elimina una canción existente de la base de datos.

    - Valida que la canción existe (404 si no)
    - Elimina de MySQL
    - Retorna mensaje de éxito
    """
    row_existente = fetch_cancion_by_id(cancion_id)

    if not row_existente:
        raise HTTPException(
            status_code=404,
            detail=f"Canción con ID {cancion_id} no encontrada"
        )

    eliminado = delete_cancion(cancion_id)

    if not eliminado:
        raise HTTPException(
            status_code=500,
            detail="Error al eliminar la canción de la base de datos"
        )

    return {
        "mensaje": "Canción eliminada exitosamente",
        "id_cancion": cancion_id
    }
