"""
Capa de Acceso a Datos (Data Access Layer) — Patrón Repository.

Centraliza todas las operaciones SQL contra la tabla `cancion`.
Usa mysql-connector-python con sentencias SQL nativas (sin ORM).
"""

from dotenv import load_dotenv, find_dotenv
import os
import mysql.connector
from typing import List, Dict, Any, cast
from mysql.connector.cursor import MySQLCursorDict

# Carga .env desde la raíz del proyecto
load_dotenv(find_dotenv())


# ========================
# Conexión a la base de datos
# ========================

def get_connection():
    """Crea y devuelve una conexión a MySQL/MariaDB."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "lavender"),
        password=os.getenv("DB_PASSWORD", "lavender123"),
        database=os.getenv("DB_NAME", "lavendertunes"),
        port=int(os.getenv("DB_PORT", "3306")),
        charset="utf8mb4"
    )


# ========================
# Funciones CRUD
# ========================

def fetch_all_canciones() -> List[Dict[str, Any]]:
    """
    Ejecuta SELECT * FROM cancion y devuelve una lista de dicts.
    """
    conn = None
    try:
        conn = get_connection()

        cur: MySQLCursorDict
        cur = conn.cursor(dictionary=True)  # type: ignore[assignment]

        try:
            cur.execute(
                """
                SELECT
                    id_cancion,
                    titulo,
                    artista,
                    album,
                    genero,
                    duracion
                FROM cancion
                ORDER BY titulo;
                """
            )

            rows = cast(List[Dict[str, Any]], cur.fetchall())
            return rows

        finally:
            cur.close()

    finally:
        if conn:
            conn.close()


def fetch_cancion_by_id(cancion_id: int) -> Dict[str, Any] | None:
    """
    Obtiene una canción por su ID.
    Retorna un dict con los datos o None si no existe.
    """
    conn = None
    try:
        conn = get_connection()

        cur: MySQLCursorDict
        cur = conn.cursor(dictionary=True)  # type: ignore[assignment]

        try:
            cur.execute(
                """
                SELECT
                    id_cancion,
                    titulo,
                    artista,
                    album,
                    genero,
                    duracion
                FROM cancion
                WHERE id_cancion = %s
                """,
                (cancion_id,)
            )
            result = cur.fetchone()
            return dict(result) if result else None
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def insert_cancion(
    titulo: str,
    artista: str,
    album: str | None,
    genero: str,
    duracion: int
) -> int:
    """
    Inserta una nueva canción en la base de datos.
    Retorna el ID de la canción insertada.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO cancion
                    (titulo, artista, album, genero, duracion)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    titulo,
                    artista,
                    album,
                    genero,
                    duracion
                )
            )
            conn.commit()
            return cur.lastrowid or 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def update_cancion(
    cancion_id: int,
    titulo: str,
    artista: str,
    album: str | None,
    genero: str,
    duracion: int
) -> bool:
    """
    Actualiza los datos de una canción existente.
    Retorna True si se actualizó correctamente, False si no se encontró.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                UPDATE cancion
                SET
                    titulo = %s,
                    artista = %s,
                    album = %s,
                    genero = %s,
                    duracion = %s
                WHERE id_cancion = %s
                """,
                (
                    titulo,
                    artista,
                    album,
                    genero,
                    duracion,
                    cancion_id
                )
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def delete_cancion(cancion_id: int) -> bool:
    """
    Elimina una canción de la base de datos por su ID.
    Retorna True si se eliminó correctamente, False si no se encontró.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "DELETE FROM cancion WHERE id_cancion = %s",
                (cancion_id,)
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()
