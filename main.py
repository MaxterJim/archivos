from fastapi import FastAPI
from typing import Union
import pyodbc
import pdb
from models import Cliente

app = FastAPI()

def get_connection():
    return pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=VentaReal;Trusted_Connection=yes;')

@app.get("/")
def main():
    return {"Hola": "Mundo"}

#Leer los registros

@app.get("/productos")
def listarotodo():
    cursor = "Hola"
    return cursor
    
#Listar todos los clientes
@app.get("/listarclientes")
def clientes():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT TOP 100 * FROM cliente")        
        columnas = [col[0] for col in cursor.description]
        resultados = []
        for fila in cursor.fetchall():
            #pdb.set_trace()
            fila_dict = dict(zip(columnas, fila))
            resultados.append(fila_dict)
    except Exception as e:
        return {"error": str(e)}
    finally:
        cursor.close()
        conn.close()
    return resultados

@app.post("/crearcliente")
def crear(nombre: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO cliente (nombre) OUTPUT INSERTED.id VALUES (?)", (nombre,))
        nuevo_id = cursor.fetchone()[0]
        conn.commit()
        return Cliente(id=nuevo_id, nombre=nombre)
    except Exception as e:
        return {"error": str(e)}
    finally:
        cursor.close()
        conn.close()

@app.put("/actualizarcliente/{id}")
def actualizar(id: int, nombre: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE cliente SET nombre = ? WHERE id = ?", (nombre, id))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        conn.commit()
        return {"mensaje": f"Cliente con ID {id} actualizado a '{nombre}'"}
    except Exception as e:
        return {"error": str(e)}
    finally:
        cursor.close()
        conn.close()

@app.delete("/eliminarcliente/{id}")
def eliminar(id: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # 1. Obtener el nombre del cliente antes de eliminar
        cursor.execute("SELECT nombre FROM cliente WHERE id = ?", (id,))
        fila = cursor.fetchone()
        if not fila:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        nombre_cliente = fila[0]
        
        cursor.execute("DELETE FROM cliente WHERE id = ?", (id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        conn.commit()
        return {"mensaje": f"Cliente '{nombre_cliente}' con ID {id} eliminado exitosamente."}
    except Exception as e:
        return {"error": str(e)}
    finally:
        cursor.close()
        conn.close()


    